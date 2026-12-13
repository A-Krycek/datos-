from datetime import date, datetime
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
    categoria: Optional[str] = Field(None, max_length=100)
    modelo: Optional[str] = Field(None, max_length=160)
    specs: Optional[str] = Field(None, max_length=500)
    codigo_qr: str = Field(..., min_length=1, max_length=50, pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
    numero_serie: Optional[str] = Field(None, max_length=50, json_schema_extra={"example": "SN-DELL-9921"})
    id_modelo: int = Field(..., ge=1, json_schema_extra={"example": 1})
    id_lote: Optional[int] = Field(None, ge=1, json_schema_extra={"example": 1})
    id_condicion: int = Field(..., ge=1, le=4, json_schema_extra={"example": 1})
    peso_kg: float = Field(..., ge=0.05, le=300, multiple_of=0.01, json_schema_extra={"example": 8.5})
    observaciones: Optional[str] = Field(None, max_length=2000)
    id_centro_inicial: int = Field(..., ge=1, json_schema_extra={"example": 1})


class DispositivoUpdate(DeviceInput):
    revision: int = Field(ge=1)
    specs: Optional[str] = Field(None, max_length=500)
    numero_serie: Optional[str] = Field(None, max_length=50)
    id_modelo: Optional[int] = Field(None, ge=1)
    id_condicion: Optional[int] = Field(None, ge=1, le=4)
    peso_kg: Optional[float] = Field(None, ge=0.05, le=300, multiple_of=0.01)
    observaciones: Optional[str] = Field(None, max_length=2000)
    id_centro: Optional[int] = Field(None, ge=1)


class BajaDispositivoRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    motivo: str = Field(default="Baja técnica autorizada", min_length=1, max_length=500)


class HistorialEstadoItem(BaseModel):
    id_usuario: Optional[int] = None
    model_config = ConfigDict(from_attributes=True)
    numero_secuencia: int
    id_estado: int
    fecha_inicio: datetime
    fecha_fin: Optional[datetime] = None
    observacion: Optional[str] = None


class DispositivoResponse(BaseModel):
    revision: int
    tiene_foto: bool = False
    categoria: Optional[str] = None
    modelo: Optional[str] = None
    specs: Optional[str] = None
    id_lote: Optional[int] = None
    evaluacion: Optional[Dict[str, Any]] = None
    destino: Optional[Dict[str, Any]] = None
    en_transito: bool = False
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
    model_config = ConfigDict(str_strip_whitespace=True)
    id_estado_nuevo: int = Field(..., ge=1, le=8, json_schema_extra={"example": 3})
    observacion: str = Field(..., min_length=1, json_schema_extra={"example": "Evaluación técnica completada exitosamente"})


class LoteCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    generador_nombre: Optional[str] = Field(None, max_length=160)
    centro_nombre: Optional[str] = Field(None, max_length=160)
    codigo_lote: str = Field(..., min_length=1, max_length=30, json_schema_extra={"example": "LOT-2026-004"})
    id_generador: int = Field(default=1)
    cantidad_declarada: int = Field(..., ge=1, le=500, json_schema_extra={"example": 10})
    peso_declarado_kg: Optional[float] = Field(None, ge=0.5, multiple_of=0.1, json_schema_extra={"example": 85.0})
    observaciones: Optional[str] = None


class LoteResponse(BaseModel):
    generador_nombre: Optional[str] = Field(None, max_length=160)
    centro_nombre: Optional[str] = Field(None, max_length=160)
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


class CustodyInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class EvaluacionCreate(CustodyInput):
    encendido: str = Field(pattern="^(OK|ERROR_POST|NO_POWER|INTERMITENTE)$")
    pieza: Optional[str] = Field(None, max_length=120)
    estado_pieza: Optional[str] = Field(None, max_length=120)
    operacion: str = Field(min_length=12, max_length=64)
    codigo_qr: str = Field(min_length=1)
    id_clasificacion: int = Field(ge=1, le=4)
    diagnostico_funcional: str = Field(min_length=1, max_length=2000)
    diagnostico_estetico: str = Field(min_length=1, max_length=2000)
    aprobado_reutilizacion: bool


class DestinoFinalCreate(CustodyInput):
    codigo_qr: str = Field(min_length=1)
    id_tipo_destino: int = Field(ge=1, le=3)
    entidad_receptora: str = Field(min_length=1, max_length=120)
    certificado_numero: str = Field(min_length=1, max_length=60)
    fecha_entrega: date
    observaciones: str = Field(min_length=1, max_length=2000)


class MovimientoCreate(CustodyInput):
    origen: int = Field(gt=0)
    destino: int = Field(gt=0)
    transportista: str = Field(min_length=1, max_length=150)
    codigos: List[str] = Field(min_length=1, max_length=200)
    observaciones: Optional[str] = None


class StatsDashboardResponse(BaseModel):
    total_dispositivos: int
    total_kg: float
    tasa_reutilizacion_pct: float
    tasa_reciclaje_pct: float
    capacidad_red_semanal_kg: Optional[float] = None
    total_lotes: int
    equipos_en_proceso: int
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
