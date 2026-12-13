import hashlib
import io
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2] / "produccion"
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from serverless.functions.compliance_certificate.handler import lambda_handler as compliance_handler  # noqa: E402
from serverless.functions.evidence_validator.handler import lambda_handler as validator_handler  # noqa: E402
from serverless.functions.traceability_audit.handler import lambda_handler as audit_handler  # noqa: E402


class FakeDynamoTable:
    def __init__(self, initial_items=None):
        self.items = list(initial_items or [])

    def put_item(self, Item):
        self.items.append(dict(Item))
        return {"ResponseMetadata": {"HTTPStatusCode": 200}}

    def query(self, **_kwargs):
        return {"Items": list(self.items)}


class FakeDynamoResource:
    def __init__(self, table):
        self._table = table

    def Table(self, _name):
        return self._table


class FakeSNSClient:
    def __init__(self):
        self.published = []

    def publish(self, **kwargs):
        self.published.append(kwargs)
        return {"MessageId": "sns-msg-1"}


class FakeS3Client:
    def __init__(self, objects=None, metadata=None):
        self.objects = list(objects or [])
        self.metadata = dict(metadata or {})
        self.put_calls = []

    def list_objects_v2(self, **_kwargs):
        return {"Contents": self.objects}

    def get_object(self, **_kwargs):
        return {"Metadata": self.metadata, "Body": io.BytesIO(b"x" * 2048)}

    def put_object(self, **kwargs):
        self.put_calls.append(kwargs)
        return {"ETag": '"fake-etag"'}

    def generate_presigned_url(self, _op, Params=None, **_kwargs):
        return f"https://s3.example.test/{Params['Bucket']}/{Params['Key']}?signed=1"


def test_traceability_audit_sqs_partial_batch_and_sns_alert(monkeypatch):
    monkeypatch.setenv("AUDIT_TABLE_NAME", "test-audit-table")
    monkeypatch.setenv("ALERTS_TOPIC_ARN", "arn:aws:sns:us-east-1:123456789012:ecoraee-alerts")

    table = FakeDynamoTable()
    ddb = FakeDynamoResource(table)
    sns = FakeSNSClient()

    sqs_event = {
        "Records": [
            {
                "messageId": "m-1",
                "body": json.dumps(
                    {
                        "event_id": "ev-1",
                        "event_type": "FINAL_DESTINATION_RECORDED",
                        "timestamp": "2026-12-09T15:00:00Z",
                        "source_service": "devices-service",
                        "codigo_qr": "QR-UIDA-PC-001",
                        "payload": {"certificado_numero": "ACTA-2026-01"},
                    }
                ),
            },
            {
                "messageId": "m-bad",
                "body": "{not-valid-json",
            },
        ]
    }

    result = audit_handler(sqs_event, dynamodb_resource=ddb, sns_client=sns)
    assert result["processed"] == 1
    assert result["batchItemFailures"] == [{"itemIdentifier": "m-bad"}]
    assert len(table.items) == 1
    assert len(sns.published) == 1

    # Consulta vía API Gateway
    api_resp = audit_handler({"pathParameters": {"codigo_qr": "QR-UIDA-PC-001"}}, dynamodb_resource=ddb)
    assert api_resp["statusCode"] == 200
    parsed = json.loads(api_resp["body"])
    assert parsed["total_eventos_auditoria"] == 1
    assert parsed["eventos"][0]["event_type"] == "FINAL_DESTINATION_RECORDED"


def test_compliance_certificate_report_and_s3_archive(monkeypatch):
    monkeypatch.setenv("AUDIT_TABLE_NAME", "test-audit-table")
    monkeypatch.setenv("EVIDENCES_BUCKET_NAME", "test-evidences-bucket")

    table = FakeDynamoTable(
        initial_items=[
            {"codigo_qr": "QR-UIDA-PC-001", "event_type": "DEVICE_REGISTERED"},
            {"codigo_qr": "QR-UIDA-PC-001", "event_type": "FINAL_DESTINATION_RECORDED"},
        ]
    )
    ddb = FakeDynamoResource(table)
    s3 = FakeS3Client(objects=[{"Key": "evidencias/QR-UIDA-PC-001/foto.jpg", "Size": 1024}])

    resp = compliance_handler(
        {
            "pathParameters": {"codigo_qr": "QR-UIDA-PC-001"},
            "queryStringParameters": {"archive": "true"},
        },
        dynamodb_resource=ddb,
        s3_client=s3,
    )
    assert resp["statusCode"] == 200
    body = json.loads(resp["body"])
    assert body["estado_cumplimiento"] == "CERRADO_CERTIFICADO"
    assert body["total_eventos_auditados"] == 2
    assert body["total_evidencias_s3"] == 1
    assert len(s3.put_calls) == 1
    assert "report_presigned_url" in body

    # 404 cuando no hay eventos ni evidencias
    empty_ddb = FakeDynamoResource(FakeDynamoTable())
    empty_s3 = FakeS3Client(objects=[])
    not_found = compliance_handler(
        {"pathParameters": {"codigo_qr": "QR-INEXISTENTE"}},
        dynamodb_resource=empty_ddb,
        s3_client=empty_s3,
    )
    assert not_found["statusCode"] == 404


def test_evidence_validator_s3_trigger_valid_and_rejected(monkeypatch):
    monkeypatch.setenv("AUDIT_TABLE_NAME", "test-audit-table")
    monkeypatch.setenv("ALERTS_TOPIC_ARN", "arn:aws:sns:us-east-1:123456789012:ecoraee-alerts")

    table = FakeDynamoTable()
    ddb = FakeDynamoResource(table)
    sns = FakeSNSClient()

    valid_s3 = FakeS3Client(metadata={"sha256": hashlib.sha256(b"x" * 2048).hexdigest()})
    res_ok = validator_handler(
        {
            "Records": [
                {
                    "s3": {
                        "bucket": {"name": "test-bucket"},
                        "object": {"key": "evidencias/QR-UIDA-PC-001/foto.jpg", "size": 2048},
                    }
                }
            ]
        },
        s3_client=valid_s3,
        dynamodb_resource=ddb,
        sns_client=sns,
    )
    assert res_ok["validated"] == 1
    assert res_ok["results"][0]["status"] == "VERIFIED"
    assert len(sns.published) == 0

    mismatch = validator_handler(
        {"Records": [{"s3": {"bucket": {"name": "test-bucket"},
                             "object": {"key": "evidencias/QR/test.png", "size": 2048}}}]},
        s3_client=FakeS3Client(metadata={"sha256": "0" * 64}), dynamodb_resource=ddb, sns_client=FakeSNSClient()
    )
    assert mismatch["results"][0]["status"] == "REJECTED"
    invalid_s3 = FakeS3Client(metadata={})
    res_bad = validator_handler(
        {
            "Records": [
                {
                    "s3": {
                        "bucket": {"name": "test-bucket"},
                        "object": {"key": "evidencias/QR-UIDA-PC-001/malware.exe", "size": 99999999},
                    }
                }
            ]
        },
        s3_client=invalid_s3,
        dynamodb_resource=ddb,
        sns_client=sns,
    )
    assert res_bad["results"][0]["status"] == "REJECTED"
    assert len(sns.published) == 1


def test_serverless_cors_header_omits_wildcard_when_unset(monkeypatch):
    monkeypatch.delenv("CORS_ALLOW_ORIGIN", raising=False)
    res_unset = audit_handler({"pathParameters": {}})
    assert "Access-Control-Allow-Origin" not in res_unset["headers"]

    monkeypatch.setenv("CORS_ALLOW_ORIGIN", "https://ecoraee.uide.edu.ec")
    res_set = compliance_handler({"pathParameters": {}})
    assert res_set["headers"]["Access-Control-Allow-Origin"] == "https://ecoraee.uide.edu.ec"
