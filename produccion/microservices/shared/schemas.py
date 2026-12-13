from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


class HealthResponse(BaseModel):
    status: str
    service: str
    environment: str
    database: str


class Token(BaseModel):
    access_token: str
    token_type: str
    username: str
    role: str


class TokenVerifyResponse(BaseModel):
    valid: bool
    user_id: int
    username: str
    role: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id_usuario: int
    username: str
    role: str
    activo: bool


class DeviceInput(BaseModel):
    model_config = {"str_strip_whitespace": True}

    @field_validator("numero_serie", check_fields=False)
    @classmethod
    def normalize_serial(cls, value):
        return value.upper() if value else None


class DispositivoCreate(DeviceInput):
    codigo_qr: str = Field(..., min_length=1, max_length=50, json_schema_extra={"example": "QR-UIDA-PC-999"})
    numero_serie: Optional[str] = Field(None, json_schema_extra={"example": "SN-DELL-9921"})
    id_modelo: int = Field(..., json_schema_extra={"example": 1})
    id_lote: Optional[int] = Field(None, json_schema_extra={"example": 1})
    id_condicion: int = Field(..., json_schema_extra={"example": 1})
    peso_kg: float = Field(..., gt=0, json_schema_extra={"example": 8.5})
    observaciones: Optional[str] = None
    id_centro_inicial: int = Field(..., json_schema_extra={"example": 1})


class DispositivoUpdate(DeviceInput):
    numero_serie: Optional[str] = None
    id_modelo: Optional[int] = None
    id_condicion: Optional[int] = None
    peso_kg: Optional[float] = Field(None, gt=0)
    observaciones: Optional[str] = None
    id_centro: Optional[int] = None


class HistorialEstadoItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    numero_secuencia: int
    id_estado: int
    fecha_inicio: datetime
    fecha_fin: Optional[datetime] = None
    observacion: Optional[str] = None


class DispositivoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id_dispositivo: int
    codigo_qr: str
    numero_serie: Optional[str] = None
    id_modelo: int
    id_condicion: int
    peso_kg: float
    fecha_registro: datetime
    observaciones: Optional[str] = None
    id_centro_actual: Optional[int] = 1
    activo: Optional[bool] = True
    historial: List[HistorialEstadoItem] = []


class DispositivoPage(BaseModel):
    items: List[DispositivoResponse]
    total: int
    limit: int
    offset: int


class HistorialTrazabilidadResponse(BaseModel):
    id_dispositivo: int
    codigo_qr: str
    total_eventos: int
    historial: List[HistorialEstadoItem]


class CambioEstadoRequest(BaseModel):
    id_estado_nuevo: int = Field(..., ge=1, le=8, json_schema_extra={"example": 3})
    observacion: str = Field(..., json_schema_extra={"example": "Evaluación técnica completada exitosamente"})


class LoteCreate(BaseModel):
    codigo_lote: str = Field(..., json_schema_extra={"example": "LOT-2026-004"})
    id_generador: int = Field(default=1)
    cantidad_declarada: int = Field(..., gt=0, json_schema_extra={"example": 10})
    peso_declarado_kg: Optional[float] = Field(None, gt=0, json_schema_extra={"example": 85.0})
    observaciones: Optional[str] = None


class LoteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id_lote: int
    codigo_lote: str
    id_generador: int
    cantidad_declarada: int
    peso_declarado_kg: Optional[float] = None
    observaciones: Optional[str] = None
    fecha_registro: datetime


class CentroResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id_centro: int
    codigo_centro: str
    nombre: str
    direccion: str
    capacidad_max_unidades: int
    capacidad_max_kg: float
    activo: bool


class EvaluacionCreate(BaseModel):
    codigo_qr: str
    id_clasificacion: int = Field(..., ge=1, le=4)
    diagnostico_funcional: str
    diagnostico_estetico: str
    aprobado_reutilizacion: bool


class DestinoFinalCreate(BaseModel):
    codigo_qr: str
    id_tipo_destino: int
    entidad_receptora: str
    certificado_numero: str
    observaciones: Optional[str] = None


class StatsDashboardResponse(BaseModel):
    total_dispositivos: int
    total_kg: float
    tasa_reutilizacion_pct: float
    tasa_reciclaje_pct: float
    capacidad_red_semanal_kg: float
    distribucion_estados: Dict[str, int]
    distribucion_categorias: Dict[str, int]


class AristaInfo(BaseModel):
    origen: str
    destino: str
    capacidad_kg: float
    flujo_asignado_kg: float
    saturada: bool


class NetworkOptimizationResponse(BaseModel):
    origen_datos: str
    escenario: str
    flujo_maximo_total_kg: float
    corte_minimo_capacidad_kg: float
    particion_s_fuente: List[str]
    particion_t_sumidero: List[str]
    aristas_criticas_cuello_botella: List[str]
    detalle_aristas: List[AristaInfo]
    mensaje_decision: str


class NetworkSummaryResponse(BaseModel):
    origen_datos: str
    flujo_maximo_base_kg: float
    flujo_maximo_contingencia_kg: float
    impacto_contingencia_pct: float
    aristas_criticas_base: List[str]


class FullDossierResponse(BaseModel):
    dispositivo: DispositivoResponse
    evidencias: List[Dict[str, Any]]
    total_evidencias: int
    red_logistica: Optional[Dict[str, Any]] = None
    service_status: Dict[str, str]
