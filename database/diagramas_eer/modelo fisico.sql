-- PROYECTO INTEGRADOR - SISTEMA DE GESTION Y REUTILIZACION DE RAEE
-- MOTOR: MICROSOFT SQL SERVER (T-SQL) - SSMS
-- MODELO FISICO DDL (TABLAS, CONSTRAINTS, INDICES)

CREATE DATABASE BD_REUTILIZACION_RAEE;
GO
USE BD_REUTILIZACION_RAEE;
GO

-- SECCION 1: CATALOGOS BASE Y PARAMETRICAS

-- 1. Rol de Actores
CREATE TABLE ROL_ACTOR (
    id_rol_actor INT IDENTITY(1,1),
    codigo VARCHAR(20) NOT NULL,
    nombre VARCHAR(50) NOT NULL,
    descripcion VARCHAR(255) NULL,
    CONSTRAINT PK_ROL_ACTOR PRIMARY KEY (id_rol_actor),
    CONSTRAINT UQ_ROL_ACTOR_codigo UNIQUE (codigo),
    CONSTRAINT UQ_ROL_ACTOR_nombre UNIQUE (nombre)
);

-- 2. Rol de Sistema
CREATE TABLE ROL_SISTEMA (
    id_rol_sistema INT IDENTITY(1,1),
    codigo VARCHAR(20) NOT NULL,
    nombre VARCHAR(50) NOT NULL,
    descripcion VARCHAR(255) NULL,
    CONSTRAINT PK_ROL_SISTEMA PRIMARY KEY (id_rol_sistema),
    CONSTRAINT UQ_ROL_SISTEMA_codigo UNIQUE (codigo),
    CONSTRAINT UQ_ROL_SISTEMA_nombre UNIQUE (nombre)
);

-- 3. Categorias de Dispositivos
CREATE TABLE CATEGORIA_DISPOSITIVO (
    id_categoria INT IDENTITY(1,1),
    codigo VARCHAR(20) NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    descripcion VARCHAR(255) NULL,
    CONSTRAINT PK_CATEGORIA_DISPOSITIVO PRIMARY KEY (id_categoria),
    CONSTRAINT UQ_CATEGORIA_DISPOSITIVO_codigo UNIQUE (codigo),
    CONSTRAINT UQ_CATEGORIA_DISPOSITIVO_nombre UNIQUE (nombre)
);

-- 4. Marcas
CREATE TABLE MARCA (
    id_marca INT IDENTITY(1,1),
    nombre VARCHAR(60) NOT NULL,
    CONSTRAINT PK_MARCA PRIMARY KEY (id_marca),
    CONSTRAINT UQ_MARCA_nombre UNIQUE (nombre)
);

-- 5. Perfil de Configuracion
CREATE TABLE PERFIL_CONFIGURACION (
    id_perfil BIGINT IDENTITY(1,1),
    codigo_perfil VARCHAR(30) NOT NULL,
    nombre VARCHAR(80) NOT NULL,
    descripcion VARCHAR(255) NULL,
    activo BIT NOT NULL DEFAULT 1,
    CONSTRAINT PK_PERFIL_CONFIGURACION PRIMARY KEY (id_perfil),
    CONSTRAINT UQ_PERFIL_CONFIGURACION_codigo UNIQUE (codigo_perfil)
);

-- 6. Tipos de Componentes
CREATE TABLE TIPO_COMPONENTE (
    id_tipo_componente INT IDENTITY(1,1),
    codigo VARCHAR(20) NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    descripcion VARCHAR(255) NULL,
    CONSTRAINT PK_TIPO_COMPONENTE PRIMARY KEY (id_tipo_componente),
    CONSTRAINT UQ_TIPO_COMPONENTE_codigo UNIQUE (codigo),
    CONSTRAINT UQ_TIPO_COMPONENTE_nombre UNIQUE (nombre)
);

-- 7. Tipo de Centro
CREATE TABLE TIPO_CENTRO (
    id_tipo_centro INT IDENTITY(1,1),
    codigo VARCHAR(20) NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    descripcion VARCHAR(255) NULL,
    CONSTRAINT PK_TIPO_CENTRO PRIMARY KEY (id_tipo_centro),
    CONSTRAINT UQ_TIPO_CENTRO_codigo UNIQUE (codigo),
    CONSTRAINT UQ_TIPO_CENTRO_nombre UNIQUE (nombre)
);

-- 8. Condicion del Dispositivo
CREATE TABLE CONDICION_DISPOSITIVO (
    id_condicion INT IDENTITY(1,1),
    codigo VARCHAR(20) NOT NULL,
    nombre VARCHAR(50) NOT NULL,
    descripcion VARCHAR(255) NULL,
    CONSTRAINT PK_CONDICION_DISPOSITIVO PRIMARY KEY (id_condicion),
    CONSTRAINT UQ_CONDICION_DISPOSITIVO_codigo UNIQUE (codigo),
    CONSTRAINT UQ_CONDICION_DISPOSITIVO_nombre UNIQUE (nombre)
);

-- 9. Clasificacion Tecnica
CREATE TABLE CLASIFICACION_TECNICA (
    id_clasificacion INT IDENTITY(1,1),
    codigo VARCHAR(20) NOT NULL,
    nombre VARCHAR(50) NOT NULL,
    descripcion VARCHAR(255) NULL,
    CONSTRAINT PK_CLASIFICACION_TECNICA PRIMARY KEY (id_clasificacion),
    CONSTRAINT UQ_CLASIFICACION_TECNICA_codigo UNIQUE (codigo),
    CONSTRAINT UQ_CLASIFICACION_TECNICA_nombre UNIQUE (nombre)
);

-- 10. Estado del Dispositivo
CREATE TABLE ESTADO_DISPOSITIVO (
    id_estado INT IDENTITY(1,1),
    codigo VARCHAR(20) NOT NULL,
    nombre VARCHAR(50) NOT NULL,
    descripcion VARCHAR(255) NULL,
    CONSTRAINT PK_ESTADO_DISPOSITIVO PRIMARY KEY (id_estado),
    CONSTRAINT UQ_ESTADO_DISPOSITIVO_codigo UNIQUE (codigo),
    CONSTRAINT UQ_ESTADO_DISPOSITIVO_nombre UNIQUE (nombre)
);

-- 11. Tipo de Trabajo
CREATE TABLE TIPO_TRABAJO (
    id_tipo_trabajo INT IDENTITY(1,1),
    codigo VARCHAR(20) NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    descripcion VARCHAR(255) NULL,
    CONSTRAINT PK_TIPO_TRABAJO PRIMARY KEY (id_tipo_trabajo),
    CONSTRAINT UQ_TIPO_TRABAJO_codigo UNIQUE (codigo),
    CONSTRAINT UQ_TIPO_TRABAJO_nombre UNIQUE (nombre)
);

-- 12. Estado de Orden de Trabajo
CREATE TABLE ESTADO_ORDEN (
    id_estado_orden INT IDENTITY(1,1),
    codigo VARCHAR(20) NOT NULL,
    nombre VARCHAR(50) NOT NULL,
    CONSTRAINT PK_ESTADO_ORDEN PRIMARY KEY (id_estado_orden),
    CONSTRAINT UQ_ESTADO_ORDEN_codigo UNIQUE (codigo),
    CONSTRAINT UQ_ESTADO_ORDEN_nombre UNIQUE (nombre)
);

-- 13. Tipo de Tratamiento
CREATE TABLE TIPO_TRATAMIENTO (
    id_tipo_tratamiento INT IDENTITY(1,1),
    codigo VARCHAR(20) NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    descripcion VARCHAR(255) NULL,
    CONSTRAINT PK_TIPO_TRATAMIENTO PRIMARY KEY (id_tipo_tratamiento),
    CONSTRAINT UQ_TIPO_TRATAMIENTO_codigo UNIQUE (codigo),
    CONSTRAINT UQ_TIPO_TRATAMIENTO_nombre UNIQUE (nombre)
);

-- 14. Estado de Movimiento Logistico
CREATE TABLE ESTADO_MOVIMIENTO (
    id_estado_movimiento INT IDENTITY(1,1),
    codigo VARCHAR(20) NOT NULL,
    nombre VARCHAR(50) NOT NULL,
    CONSTRAINT PK_ESTADO_MOVIMIENTO PRIMARY KEY (id_estado_movimiento),
    CONSTRAINT UQ_ESTADO_MOVIMIENTO_codigo UNIQUE (codigo),
    CONSTRAINT UQ_ESTADO_MOVIMIENTO_nombre UNIQUE (nombre)
);

-- 15. Tipo de Destino Final
CREATE TABLE TIPO_DESTINO (
    id_tipo_destino INT IDENTITY(1,1),
    codigo VARCHAR(20) NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    descripcion VARCHAR(255) NULL,
    CONSTRAINT PK_TIPO_DESTINO PRIMARY KEY (id_tipo_destino),
    CONSTRAINT UQ_TIPO_DESTINO_codigo UNIQUE (codigo),
    CONSTRAINT UQ_TIPO_DESTINO_nombre UNIQUE (nombre)
);

-- 16. Tipo de Evidencia
CREATE TABLE TIPO_EVIDENCIA (
    id_tipo_evidencia INT IDENTITY(1,1),
    codigo VARCHAR(20) NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    descripcion VARCHAR(255) NULL,
    CONSTRAINT PK_TIPO_EVIDENCIA PRIMARY KEY (id_tipo_evidencia),
    CONSTRAINT UQ_TIPO_EVIDENCIA_codigo UNIQUE (codigo),
    CONSTRAINT UQ_TIPO_EVIDENCIA_nombre UNIQUE (nombre)
);

-- SECCION 2: PERSONAS, ACTORES Y SEGURIDAD DE ACCESO

-- 17. Persona
CREATE TABLE PERSONA (
    id_persona BIGINT IDENTITY(1,1),
    correo VARCHAR(100) NOT NULL,
    telefono VARCHAR(25) NULL,
    direccion VARCHAR(200) NULL,
    fecha_registro DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    estado VARCHAR(20) NOT NULL DEFAULT 'ACTIVO',
    CONSTRAINT PK_PERSONA PRIMARY KEY (id_persona),
    CONSTRAINT CK_PERSONA_estado CHECK (estado IN ('ACTIVO', 'INACTIVO', 'BLOQUEADO'))
);

-- 18. Persona Natural
CREATE TABLE PERSONA_NATURAL (
    id_persona BIGINT NOT NULL,
    tipo_identificacion VARCHAR(15) NOT NULL,
    numero_identificacion VARCHAR(25) NOT NULL,
    nombres VARCHAR(80) NOT NULL,
    apellidos VARCHAR(80) NOT NULL,
    CONSTRAINT PK_PERSONA_NATURAL PRIMARY KEY (id_persona),
    CONSTRAINT UQ_PERSONA_NATURAL_identificacion UNIQUE (numero_identificacion),
    CONSTRAINT FK_PERSONA_NATURAL_PERSONA FOREIGN KEY (id_persona) 
        REFERENCES PERSONA(id_persona) ON DELETE CASCADE
);

-- 19. Persona Juridica
CREATE TABLE PERSONA_JURIDICA (
    id_persona BIGINT NOT NULL,
    ruc VARCHAR(20) NOT NULL,
    razon_social VARCHAR(150) NOT NULL,
    nombre_comercial VARCHAR(150) NULL,
    CONSTRAINT PK_PERSONA_JURIDICA PRIMARY KEY (id_persona),
    CONSTRAINT UQ_PERSONA_JURIDICA_ruc UNIQUE (ruc),
    CONSTRAINT FK_PERSONA_JURIDICA_PERSONA FOREIGN KEY (id_persona) 
        REFERENCES PERSONA(id_persona) ON DELETE CASCADE
);

-- 20. Persona y sus Roles de Actor
CREATE TABLE PERSONA_ROL_ACTOR (
    id_persona BIGINT NOT NULL,
    id_rol_actor INT NOT NULL,
    fecha_inicio DATE NOT NULL DEFAULT CAST(SYSDATETIME() AS DATE),
    fecha_fin DATE NULL,
    activo BIT NOT NULL DEFAULT 1,
    CONSTRAINT PK_PERSONA_ROL_ACTOR PRIMARY KEY (id_persona, id_rol_actor),
    CONSTRAINT FK_PRA_PERSONA FOREIGN KEY (id_persona) 
        REFERENCES PERSONA(id_persona),
    CONSTRAINT FK_PRA_ROL FOREIGN KEY (id_rol_actor) 
        REFERENCES ROL_ACTOR(id_rol_actor),
    CONSTRAINT CK_PRA_fechas CHECK (fecha_fin IS NULL OR fecha_fin >= fecha_inicio)
);

-- 21. Empleado
CREATE TABLE EMPLEADO (
    id_empleado BIGINT IDENTITY(1,1),
    id_persona BIGINT NOT NULL,
    codigo_empleado VARCHAR(25) NOT NULL,
    correo_institucional VARCHAR(100) NOT NULL,
    fecha_ingreso DATE NOT NULL,
    estado VARCHAR(20) NOT NULL DEFAULT 'ACTIVO',
    CONSTRAINT PK_EMPLEADO PRIMARY KEY (id_empleado),
    CONSTRAINT UQ_EMPLEADO_persona UNIQUE (id_persona),
    CONSTRAINT UQ_EMPLEADO_codigo UNIQUE (codigo_empleado),
    CONSTRAINT UQ_EMPLEADO_correo UNIQUE (correo_institucional),
    CONSTRAINT FK_EMPLEADO_PERSONA_NATURAL FOREIGN KEY (id_persona) 
        REFERENCES PERSONA_NATURAL(id_persona),
    CONSTRAINT CK_EMPLEADO_estado CHECK (estado IN ('ACTIVO', 'LICENCIA', 'INACTIVO'))
);

-- 22. Usuario
CREATE TABLE USUARIO (
    id_usuario BIGINT IDENTITY(1,1),
    id_empleado BIGINT NOT NULL,
    username VARCHAR(50) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    activo BIT NOT NULL DEFAULT 1,
    ultimo_acceso DATETIME2(0) NULL,
    CONSTRAINT PK_USUARIO PRIMARY KEY (id_usuario),
    CONSTRAINT UQ_USUARIO_empleado UNIQUE (id_empleado),
    CONSTRAINT UQ_USUARIO_username UNIQUE (username),
    CONSTRAINT FK_USUARIO_EMPLEADO FOREIGN KEY (id_empleado) 
        REFERENCES EMPLEADO(id_empleado)
);

-- 23. Roles por Usuario
CREATE TABLE USUARIO_ROL (
    id_usuario BIGINT NOT NULL,
    id_rol_sistema INT NOT NULL,
    CONSTRAINT PK_USUARIO_ROL PRIMARY KEY (id_usuario, id_rol_sistema),
    CONSTRAINT FK_UR_USUARIO FOREIGN KEY (id_usuario) 
        REFERENCES USUARIO(id_usuario) ON DELETE CASCADE,
    CONSTRAINT FK_UR_ROL FOREIGN KEY (id_rol_sistema) 
        REFERENCES ROL_SISTEMA(id_rol_sistema)
);

-- SECCION 3: CENTROS, LOGISTICA Y ENTRADA DE LOTES

-- 24. Centro de Acopio
CREATE TABLE CENTRO_ACOPIO (
    id_centro BIGINT IDENTITY(1,1),
    id_tipo_centro INT NOT NULL,
    codigo_centro VARCHAR(25) NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    direccion VARCHAR(200) NOT NULL,
    capacidad_max_unidades INT NOT NULL,
    capacidad_max_kg DECIMAL(10,2) NOT NULL,
    activo BIT NOT NULL DEFAULT 1,
    CONSTRAINT PK_CENTRO_ACOPIO PRIMARY KEY (id_centro),
    CONSTRAINT UQ_CENTRO_ACOPIO_codigo UNIQUE (codigo_centro),
    CONSTRAINT FK_CENTRO_TIPO FOREIGN KEY (id_tipo_centro) 
        REFERENCES TIPO_CENTRO(id_tipo_centro),
    CONSTRAINT CK_CENTRO_capacidades CHECK (capacidad_max_unidades > 0 AND capacidad_max_kg > 0)
);

-- 25. Solicitud de Recoleccion
CREATE TABLE SOLICITUD_RECOLECCION (
    id_solicitud BIGINT IDENTITY(1,1),
    id_generador BIGINT NOT NULL,
    fecha_solicitud DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    direccion_recoleccion VARCHAR(200) NOT NULL,
    fecha_programada DATETIME2(0) NULL,
    estado VARCHAR(20) NOT NULL DEFAULT 'PENDIENTE',
    observaciones VARCHAR(500) NULL,
    CONSTRAINT PK_SOLICITUD_RECOLECCION PRIMARY KEY (id_solicitud),
    CONSTRAINT FK_SOLICITUD_PERSONA FOREIGN KEY (id_generador) 
        REFERENCES PERSONA(id_persona),
    CONSTRAINT CK_SOLICITUD_estado CHECK (estado IN ('PENDIENTE', 'PROGRAMADA', 'EN_CAMINO', 'ATENDIDA', 'CANCELADA'))
);

-- 26. Lote
CREATE TABLE LOTE (
    id_lote BIGINT IDENTITY(1,1),
    codigo_lote VARCHAR(30) NOT NULL,
    id_generador BIGINT NOT NULL,
    id_solicitud BIGINT NULL,
    fecha_registro DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    cantidad_declarada INT NOT NULL,
    observaciones VARCHAR(500) NULL,
    CONSTRAINT PK_LOTE PRIMARY KEY (id_lote),
    CONSTRAINT UQ_LOTE_codigo UNIQUE (codigo_lote),
    CONSTRAINT FK_LOTE_GENERADOR FOREIGN KEY (id_generador) 
        REFERENCES PERSONA(id_persona),
    CONSTRAINT FK_LOTE_SOLICITUD FOREIGN KEY (id_solicitud) 
        REFERENCES SOLICITUD_RECOLECCION(id_solicitud),
    CONSTRAINT CK_LOTE_cantidad CHECK (cantidad_declarada > 0)
);

-- 27. Recepcion
CREATE TABLE RECEPCION (
    id_recepcion BIGINT IDENTITY(1,1),
    id_lote BIGINT NOT NULL,
    id_centro BIGINT NOT NULL,
    id_empleado BIGINT NOT NULL,
    fecha_recepcion DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    cantidad_recibida INT NOT NULL,
    peso_total_kg DECIMAL(10,2) NOT NULL,
    observaciones VARCHAR(500) NULL,
    CONSTRAINT PK_RECEPCION PRIMARY KEY (id_recepcion),
    CONSTRAINT UQ_RECEPCION_lote UNIQUE (id_lote),
    CONSTRAINT FK_RECEPCION_LOTE FOREIGN KEY (id_lote) 
        REFERENCES LOTE(id_lote),
    CONSTRAINT FK_RECEPCION_CENTRO FOREIGN KEY (id_centro) 
        REFERENCES CENTRO_ACOPIO(id_centro),
    CONSTRAINT FK_RECEPCION_EMPLEADO FOREIGN KEY (id_empleado) 
        REFERENCES EMPLEADO(id_empleado),
    CONSTRAINT CK_RECEPCION_valores CHECK (cantidad_recibida >= 0 AND peso_total_kg > 0)
);

-- SECCION 4: DISPOSITIVOS Y CATALOGO DE MODELOS

-- 28. Modelo de Dispositivo
CREATE TABLE MODELO_DISPOSITIVO (
    id_modelo BIGINT IDENTITY(1,1),
    id_marca INT NOT NULL,
    id_categoria INT NOT NULL,
    nombre_modelo VARCHAR(80) NOT NULL,
    anio_modelo INT NULL,
    CONSTRAINT PK_MODELO_DISPOSITIVO PRIMARY KEY (id_modelo),
    CONSTRAINT FK_MODELO_MARCA FOREIGN KEY (id_marca) 
        REFERENCES MARCA(id_marca),
    CONSTRAINT FK_MODELO_CATEGORIA FOREIGN KEY (id_categoria) 
        REFERENCES CATEGORIA_DISPOSITIVO(id_categoria),
    CONSTRAINT CK_MODELO_anio CHECK (anio_modelo IS NULL OR (anio_modelo BETWEEN 1980 AND 2100))
);

-- 29. Dispositivo
CREATE TABLE DISPOSITIVO (
    id_dispositivo BIGINT IDENTITY(1,1),
    codigo_qr VARCHAR(50) NOT NULL,
    numero_serie VARCHAR(60) NULL,
    id_modelo BIGINT NOT NULL,
    id_perfil BIGINT NULL,
    id_lote BIGINT NULL,
    peso_kg DECIMAL(8,2) NOT NULL,
    fecha_registro DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    observaciones VARCHAR(500) NULL,
    CONSTRAINT PK_DISPOSITIVO PRIMARY KEY (id_dispositivo),
    CONSTRAINT UQ_DISPOSITIVO_qr UNIQUE (codigo_qr),
    CONSTRAINT FK_DISP_MODELO FOREIGN KEY (id_modelo) 
        REFERENCES MODELO_DISPOSITIVO(id_modelo),
    CONSTRAINT FK_DISP_PERFIL FOREIGN KEY (id_perfil) 
        REFERENCES PERFIL_CONFIGURACION(id_perfil),
    CONSTRAINT FK_DISP_LOTE FOREIGN KEY (id_lote) 
        REFERENCES LOTE(id_lote),
    CONSTRAINT CK_DISPOSITIVO_peso CHECK (peso_kg > 0)
);

-- 30. Subtipo Computadora
CREATE TABLE COMPUTADORA (
    id_dispositivo BIGINT NOT NULL,
    ram_total_gb INT NOT NULL,
    almacenamiento_total_gb INT NOT NULL,
    CONSTRAINT PK_COMPUTADORA PRIMARY KEY (id_dispositivo),
    CONSTRAINT FK_COMPUTADORA_DISPOSITIVO FOREIGN KEY (id_dispositivo) 
        REFERENCES DISPOSITIVO(id_dispositivo) ON DELETE CASCADE,
    CONSTRAINT CK_COMPUTADORA_valores CHECK (ram_total_gb > 0 AND almacenamiento_total_gb > 0)
);

-- 31. Subtipo Monitor
CREATE TABLE MONITOR (
    id_dispositivo BIGINT NOT NULL,
    pulgadas DECIMAL(4,1) NOT NULL,
    resolucion VARCHAR(30) NULL,
    tipo_panel VARCHAR(20) NULL,
    CONSTRAINT PK_MONITOR PRIMARY KEY (id_dispositivo),
    CONSTRAINT FK_MONITOR_DISPOSITIVO FOREIGN KEY (id_dispositivo) 
        REFERENCES DISPOSITIVO(id_dispositivo) ON DELETE CASCADE,
    CONSTRAINT CK_MONITOR_pulgadas CHECK (pulgadas > 0)
);

-- 32. Subtipo Impresora
CREATE TABLE IMPRESORA (
    id_dispositivo BIGINT NOT NULL,
    tecnologia_impresion VARCHAR(40) NOT NULL,
    impresion_color BIT NOT NULL DEFAULT 0,
    CONSTRAINT PK_IMPRESORA PRIMARY KEY (id_dispositivo),
    CONSTRAINT FK_IMPRESORA_DISPOSITIVO FOREIGN KEY (id_dispositivo) 
        REFERENCES DISPOSITIVO(id_dispositivo) ON DELETE CASCADE
);

-- 33. Subtipo Tablet
CREATE TABLE TABLET (
    id_dispositivo BIGINT NOT NULL,
    imei VARCHAR(20) NULL,
    almacenamiento_gb INT NOT NULL,
    sistema_operativo VARCHAR(40) NOT NULL,
    CONSTRAINT PK_TABLET PRIMARY KEY (id_dispositivo),
    CONSTRAINT UQ_TABLET_imei UNIQUE (imei),
    CONSTRAINT FK_TABLET_DISPOSITIVO FOREIGN KEY (id_dispositivo) 
        REFERENCES DISPOSITIVO(id_dispositivo) ON DELETE CASCADE,
    CONSTRAINT CK_TABLET_almacenamiento CHECK (almacenamiento_gb > 0)
);

-- 34. Subtipo Router
CREATE TABLE ROUTER (
    id_dispositivo BIGINT NOT NULL,
    numero_puertos INT NOT NULL,
    estandar_wifi VARCHAR(30) NULL,
    velocidad_maxima_mbps INT NULL,
    CONSTRAINT PK_ROUTER PRIMARY KEY (id_dispositivo),
    CONSTRAINT FK_ROUTER_DISPOSITIVO FOREIGN KEY (id_dispositivo) 
        REFERENCES DISPOSITIVO(id_dispositivo) ON DELETE CASCADE,
    CONSTRAINT CK_ROUTER_puertos CHECK (numero_puertos > 0)
);

-- 35. Subtipo Telefono
CREATE TABLE TELEFONO (
    id_dispositivo BIGINT NOT NULL,
    imei VARCHAR(20) NULL,
    almacenamiento_gb INT NOT NULL,
    sistema_operativo VARCHAR(40) NOT NULL,
    CONSTRAINT PK_TELEFONO PRIMARY KEY (id_dispositivo),
    CONSTRAINT UQ_TELEFONO_imei UNIQUE (imei),
    CONSTRAINT FK_TELEFONO_DISPOSITIVO FOREIGN KEY (id_dispositivo) 
        REFERENCES DISPOSITIVO(id_dispositivo) ON DELETE CASCADE,
    CONSTRAINT CK_TELEFONO_almacenamiento CHECK (almacenamiento_gb > 0)
);

-- SECCION 5: COMPONENTES Y DESPIECE

-- 36. Componente
CREATE TABLE COMPONENTE (
    id_componente BIGINT IDENTITY(1,1),
    id_dispositivo_origen BIGINT NULL,
    id_dispositivo_actual BIGINT NULL,
    id_tipo_componente INT NOT NULL,
    marca VARCHAR(60) NULL,
    modelo VARCHAR(60) NULL,
    numero_serie VARCHAR(60) NULL,
    capacidad VARCHAR(40) NULL,
    fecha_registro DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    fecha_extraccion DATETIME2(0) NULL,
    CONSTRAINT PK_COMPONENTE PRIMARY KEY (id_componente),
    CONSTRAINT FK_COMP_ORIGEN FOREIGN KEY (id_dispositivo_origen) 
        REFERENCES DISPOSITIVO(id_dispositivo),
    CONSTRAINT FK_COMP_ACTUAL FOREIGN KEY (id_dispositivo_actual) 
        REFERENCES DISPOSITIVO(id_dispositivo),
    CONSTRAINT FK_COMP_TIPO FOREIGN KEY (id_tipo_componente) 
        REFERENCES TIPO_COMPONENTE(id_tipo_componente)
);

-- SECCION 6: EVALUACION TECNICA, ESTADOS E INVENTARIO

-- 37. Evaluacion Tecnica
CREATE TABLE EVALUACION_TECNICA (
    id_evaluacion BIGINT IDENTITY(1,1),
    id_dispositivo BIGINT NOT NULL,
    id_tecnico BIGINT NOT NULL,
    id_condicion INT NOT NULL,
    id_clasificacion INT NOT NULL,
    fecha_evaluacion DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    diagnostico NVARCHAR(MAX) NOT NULL,
    observaciones NVARCHAR(MAX) NULL,
    CONSTRAINT PK_EVALUACION_TECNICA PRIMARY KEY (id_evaluacion),
    CONSTRAINT FK_EVAL_DISPOSITIVO FOREIGN KEY (id_dispositivo) 
        REFERENCES DISPOSITIVO(id_dispositivo),
    CONSTRAINT FK_EVAL_TECNICO FOREIGN KEY (id_tecnico) 
        REFERENCES EMPLEADO(id_empleado),
    CONSTRAINT FK_EVAL_CONDICION FOREIGN KEY (id_condicion) 
        REFERENCES CONDICION_DISPOSITIVO(id_condicion),
    CONSTRAINT FK_EVAL_CLASIFICACION FOREIGN KEY (id_clasificacion) 
        REFERENCES CLASIFICACION_TECNICA(id_clasificacion)
);

-- 38. Historial de Estados
CREATE TABLE HISTORIAL_ESTADO (
    id_dispositivo BIGINT NOT NULL,
    numero_secuencia INT NOT NULL,
    id_estado INT NOT NULL,
    id_usuario BIGINT NOT NULL,
    fecha_inicio DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    fecha_fin DATETIME2(0) NULL,
    observacion VARCHAR(300) NULL,
    CONSTRAINT PK_HISTORIAL_ESTADO PRIMARY KEY (id_dispositivo, numero_secuencia),
    CONSTRAINT FK_HE_DISPOSITIVO FOREIGN KEY (id_dispositivo) 
        REFERENCES DISPOSITIVO(id_dispositivo) ON DELETE CASCADE,
    CONSTRAINT FK_HE_ESTADO FOREIGN KEY (id_estado) 
        REFERENCES ESTADO_DISPOSITIVO(id_estado),
    CONSTRAINT FK_HE_USUARIO FOREIGN KEY (id_usuario) 
        REFERENCES USUARIO(id_usuario),
    CONSTRAINT CK_HE_fechas CHECK (fecha_fin IS NULL OR fecha_fin >= fecha_inicio)
);

-- 39. Inventario
CREATE TABLE INVENTARIO (
    id_inventario BIGINT IDENTITY(1,1),
    id_centro BIGINT NOT NULL,
    id_dispositivo BIGINT NOT NULL,
    fecha_ingreso DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    fecha_salida DATETIME2(0) NULL,
    CONSTRAINT PK_INVENTARIO PRIMARY KEY (id_inventario),
    CONSTRAINT FK_INV_CENTRO FOREIGN KEY (id_centro) 
        REFERENCES CENTRO_ACOPIO(id_centro),
    CONSTRAINT FK_INV_DISPOSITIVO FOREIGN KEY (id_dispositivo) 
        REFERENCES DISPOSITIVO(id_dispositivo),
    CONSTRAINT CK_INV_fechas CHECK (fecha_salida IS NULL OR fecha_salida >= fecha_ingreso)
);

-- SECCION 7: ORDENES DE TRABAJO Y TRATAMIENTOS

-- 40. Orden de Trabajo
CREATE TABLE ORDEN_TRABAJO (
    id_orden BIGINT IDENTITY(1,1),
    codigo_orden VARCHAR(30) NOT NULL,
    id_dispositivo BIGINT NOT NULL,
    id_responsable BIGINT NOT NULL,
    id_tipo_trabajo INT NOT NULL,
    id_estado_orden INT NOT NULL,
    fecha_apertura DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    fecha_cierre DATETIME2(0) NULL,
    descripcion NVARCHAR(MAX) NOT NULL,
    resultado NVARCHAR(MAX) NULL,
    CONSTRAINT PK_ORDEN_TRABAJO PRIMARY KEY (id_orden),
    CONSTRAINT UQ_ORDEN_TRABAJO_codigo UNIQUE (codigo_orden),
    CONSTRAINT FK_OT_DISPOSITIVO FOREIGN KEY (id_dispositivo) 
        REFERENCES DISPOSITIVO(id_dispositivo),
    CONSTRAINT FK_OT_RESPONSABLE FOREIGN KEY (id_responsable) 
        REFERENCES EMPLEADO(id_empleado),
    CONSTRAINT FK_OT_TIPO FOREIGN KEY (id_tipo_trabajo) 
        REFERENCES TIPO_TRABAJO(id_tipo_trabajo),
    CONSTRAINT FK_OT_ESTADO FOREIGN KEY (id_estado_orden) 
        REFERENCES ESTADO_ORDEN(id_estado_orden),
    CONSTRAINT CK_OT_fechas CHECK (fecha_cierre IS NULL OR fecha_cierre >= fecha_apertura)
);

-- 41. Tratamiento
CREATE TABLE TRATAMIENTO (
    id_tratamiento BIGINT IDENTITY(1,1),
    id_dispositivo BIGINT NOT NULL,
    id_orden BIGINT NULL,
    id_tipo_tratamiento INT NOT NULL,
    id_empleado BIGINT NOT NULL,
    fecha_inicio DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    fecha_fin DATETIME2(0) NULL,
    resultado NVARCHAR(MAX) NULL,
    observaciones NVARCHAR(MAX) NULL,
    CONSTRAINT PK_TRATAMIENTO PRIMARY KEY (id_tratamiento),
    CONSTRAINT FK_TRAT_DISPOSITIVO FOREIGN KEY (id_dispositivo) 
        REFERENCES DISPOSITIVO(id_dispositivo),
    CONSTRAINT FK_TRAT_ORDEN FOREIGN KEY (id_orden) 
        REFERENCES ORDEN_TRABAJO(id_orden),
    CONSTRAINT FK_TRAT_TIPO FOREIGN KEY (id_tipo_tratamiento) 
        REFERENCES TIPO_TRATAMIENTO(id_tipo_tratamiento),
    CONSTRAINT FK_TRAT_EMPLEADO FOREIGN KEY (id_empleado) 
        REFERENCES EMPLEADO(id_empleado),
    CONSTRAINT CK_TRAT_fechas CHECK (fecha_fin IS NULL OR fecha_fin >= fecha_inicio)
);

-- SECCION 8: MOVIMIENTOS INTERNOS Y DESTINO FINAL

-- 42. Movimiento
CREATE TABLE MOVIMIENTO (
    id_movimiento BIGINT IDENTITY(1,1),
    id_centro_origen BIGINT NOT NULL,
    id_centro_destino BIGINT NOT NULL,
    id_responsable BIGINT NOT NULL,
    id_estado_movimiento INT NOT NULL,
    fecha_salida DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    fecha_llegada DATETIME2(0) NULL,
    observaciones NVARCHAR(MAX) NULL,
    CONSTRAINT PK_MOVIMIENTO PRIMARY KEY (id_movimiento),
    CONSTRAINT FK_MOV_ORIGEN FOREIGN KEY (id_centro_origen) 
        REFERENCES CENTRO_ACOPIO(id_centro),
    CONSTRAINT FK_MOV_DESTINO FOREIGN KEY (id_centro_destino) 
        REFERENCES CENTRO_ACOPIO(id_centro),
    CONSTRAINT FK_MOV_RESPONSABLE FOREIGN KEY (id_responsable) 
        REFERENCES EMPLEADO(id_empleado),
    CONSTRAINT FK_MOV_ESTADO FOREIGN KEY (id_estado_movimiento) 
        REFERENCES ESTADO_MOVIMIENTO(id_estado_movimiento),
    CONSTRAINT CK_MOV_centros CHECK (id_centro_origen <> id_centro_destino),
    CONSTRAINT CK_MOV_fechas CHECK (fecha_llegada IS NULL OR fecha_llegada >= fecha_salida)
);

-- 43. Detalle de Movimiento
CREATE TABLE DETALLE_MOVIMIENTO (
    id_movimiento BIGINT NOT NULL,
    id_dispositivo BIGINT NOT NULL,
    peso_kg DECIMAL(8,2) NOT NULL,
    CONSTRAINT PK_DETALLE_MOVIMIENTO PRIMARY KEY (id_movimiento, id_dispositivo),
    CONSTRAINT FK_DM_MOVIMIENTO FOREIGN KEY (id_movimiento) 
        REFERENCES MOVIMIENTO(id_movimiento) ON DELETE CASCADE,
    CONSTRAINT FK_DM_DISPOSITIVO FOREIGN KEY (id_dispositivo) 
        REFERENCES DISPOSITIVO(id_dispositivo),
    CONSTRAINT CK_DM_peso CHECK (peso_kg > 0)
);

-- 44. Destino Final
CREATE TABLE DESTINO_FINAL (
    id_destino_final BIGINT IDENTITY(1,1),
    id_dispositivo BIGINT NOT NULL,
    id_tipo_destino INT NOT NULL,
    id_receptor BIGINT NOT NULL,
    fecha_confirmacion DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    observaciones NVARCHAR(MAX) NULL,
    CONSTRAINT PK_DESTINO_FINAL PRIMARY KEY (id_destino_final),
    CONSTRAINT UQ_DESTINO_FINAL_dispositivo UNIQUE (id_dispositivo),
    CONSTRAINT FK_DF_DISPOSITIVO FOREIGN KEY (id_dispositivo) 
        REFERENCES DISPOSITIVO(id_dispositivo),
    CONSTRAINT FK_DF_TIPO FOREIGN KEY (id_tipo_destino) 
        REFERENCES TIPO_DESTINO(id_tipo_destino),
    CONSTRAINT FK_DF_RECEPTOR FOREIGN KEY (id_receptor) 
        REFERENCES PERSONA(id_persona)
);

-- SECCION 9: GESTION DE EVIDENCIAS DIGITALES

-- 45. Evidencia
CREATE TABLE EVIDENCIA (
    id_evidencia BIGINT IDENTITY(1,1),
    id_tipo_evidencia INT NOT NULL,
    id_usuario BIGINT NOT NULL,
    ubicacion_archivo VARCHAR(350) NOT NULL,
    fecha_subida DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    descripcion VARCHAR(255) NULL,
    CONSTRAINT PK_EVIDENCIA PRIMARY KEY (id_evidencia),
    CONSTRAINT FK_EVID_TIPO FOREIGN KEY (id_tipo_evidencia) 
        REFERENCES TIPO_EVIDENCIA(id_tipo_evidencia),
    CONSTRAINT FK_EVID_USUARIO FOREIGN KEY (id_usuario) 
        REFERENCES USUARIO(id_usuario)
);

-- 46. Evidencias de Evaluaciones
CREATE TABLE EVALUACION_EVIDENCIA (
    id_evaluacion BIGINT NOT NULL,
    id_evidencia BIGINT NOT NULL,
    CONSTRAINT PK_EVALUACION_EVIDENCIA PRIMARY KEY (id_evaluacion, id_evidencia),
    CONSTRAINT FK_EE_EVALUACION FOREIGN KEY (id_evaluacion) 
        REFERENCES EVALUACION_TECNICA(id_evaluacion) ON DELETE CASCADE,
    CONSTRAINT FK_EE_EVIDENCIA FOREIGN KEY (id_evidencia) 
        REFERENCES EVIDENCIA(id_evidencia) ON DELETE CASCADE
);

-- 47. Evidencias de Movimientos
CREATE TABLE MOVIMIENTO_EVIDENCIA (
    id_movimiento BIGINT NOT NULL,
    id_evidencia BIGINT NOT NULL,
    CONSTRAINT PK_MOVIMIENTO_EVIDENCIA PRIMARY KEY (id_movimiento, id_evidencia),
    CONSTRAINT FK_ME_MOVIMIENTO FOREIGN KEY (id_movimiento) 
        REFERENCES MOVIMIENTO(id_movimiento) ON DELETE CASCADE,
    CONSTRAINT FK_ME_EVIDENCIA FOREIGN KEY (id_evidencia) 
        REFERENCES EVIDENCIA(id_evidencia) ON DELETE CASCADE
);

-- 48. Evidencias de Tratamientos
CREATE TABLE TRATAMIENTO_EVIDENCIA (
    id_tratamiento BIGINT NOT NULL,
    id_evidencia BIGINT NOT NULL,
    CONSTRAINT PK_TRATAMIENTO_EVIDENCIA PRIMARY KEY (id_tratamiento, id_evidencia),
    CONSTRAINT FK_TE_TRATAMIENTO FOREIGN KEY (id_tratamiento) 
        REFERENCES TRATAMIENTO(id_tratamiento) ON DELETE CASCADE,
    CONSTRAINT FK_TE_EVIDENCIA FOREIGN KEY (id_evidencia) 
        REFERENCES EVIDENCIA(id_evidencia) ON DELETE CASCADE
);

-- 49. Evidencias de Destino Final
CREATE TABLE DESTINO_EVIDENCIA (
    id_destino_final BIGINT NOT NULL,
    id_evidencia BIGINT NOT NULL,
    CONSTRAINT PK_DESTINO_EVIDENCIA PRIMARY KEY (id_destino_final, id_evidencia),
    CONSTRAINT FK_DE_DESTINO FOREIGN KEY (id_destino_final) 
        REFERENCES DESTINO_FINAL(id_destino_final) ON DELETE CASCADE,
    CONSTRAINT FK_DE_EVIDENCIA FOREIGN KEY (id_evidencia) 
        REFERENCES EVIDENCIA(id_evidencia) ON DELETE CASCADE
);

-- SECCION 10: MODELADO DE RED LOGISTICA

-- 50. Nodos de la Red
CREATE TABLE NODO_RED (
    id_nodo BIGINT IDENTITY(1,1),
    id_centro BIGINT NULL,
    nombre VARCHAR(100) NOT NULL,
    tipo VARCHAR(50) NOT NULL,
    CONSTRAINT PK_NODO_RED PRIMARY KEY (id_nodo),
    CONSTRAINT FK_NODO_CENTRO FOREIGN KEY (id_centro) 
        REFERENCES CENTRO_ACOPIO(id_centro)
);

-- 51. Aristas de la Red
CREATE TABLE ARISTA_RED (
    id_arista BIGINT IDENTITY(1,1),
    id_nodo_origen BIGINT NOT NULL,
    id_nodo_destino BIGINT NOT NULL,
    capacidad_unidades INT NOT NULL,
    capacidad_kg DECIMAL(10,2) NOT NULL,
    CONSTRAINT PK_ARISTA_RED PRIMARY KEY (id_arista),
    CONSTRAINT FK_ARISTA_ORIGEN FOREIGN KEY (id_nodo_origen) 
        REFERENCES NODO_RED(id_nodo),
    CONSTRAINT FK_ARISTA_DESTINO FOREIGN KEY (id_nodo_destino) 
        REFERENCES NODO_RED(id_nodo),
    CONSTRAINT CK_ARISTA_nodos CHECK (id_nodo_origen <> id_nodo_destino),
    CONSTRAINT CK_ARISTA_capacidades CHECK (capacidad_unidades >= 0 AND capacidad_kg >= 0)
);

-- 52. Escenarios de Red
CREATE TABLE ESCENARIO_RED (
    id_escenario BIGINT IDENTITY(1,1),
    nombre VARCHAR(100) NOT NULL,
    fecha DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    descripcion NVARCHAR(MAX) NULL,
    CONSTRAINT PK_ESCENARIO_RED PRIMARY KEY (id_escenario)
);

-- 53. Capacidades de Aristas por Escenario
CREATE TABLE ESCENARIO_ARISTA (
    id_escenario BIGINT NOT NULL,
    id_arista BIGINT NOT NULL,
    capacidad_unidades INT NOT NULL,
    capacidad_kg DECIMAL(10,2) NOT NULL,
    CONSTRAINT PK_ESCENARIO_ARISTA PRIMARY KEY (id_escenario, id_arista),
    CONSTRAINT FK_EA_ESCENARIO FOREIGN KEY (id_escenario) 
        REFERENCES ESCENARIO_RED(id_escenario) ON DELETE CASCADE,
    CONSTRAINT FK_EA_ARISTA FOREIGN KEY (id_arista) 
        REFERENCES ARISTA_RED(id_arista),
    CONSTRAINT CK_EA_capacidades CHECK (capacidad_unidades >= 0 AND capacidad_kg >= 0)
);

-- 54. Resultado de Flujo
CREATE TABLE RESULTADO_FLUJO (
    id_resultado BIGINT IDENTITY(1,1),
    id_escenario BIGINT NOT NULL,
    flujo_maximo DECIMAL(12,2) NOT NULL,
    unidad_medida VARCHAR(20) NOT NULL,
    fecha_ejecucion DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    CONSTRAINT PK_RESULTADO_FLUJO PRIMARY KEY (id_resultado),
    CONSTRAINT FK_RF_ESCENARIO FOREIGN KEY (id_escenario) 
        REFERENCES ESCENARIO_RED(id_escenario) ON DELETE CASCADE,
    CONSTRAINT CK_RF_flujo CHECK (flujo_maximo >= 0)
);

-- 55. Asignacion de Flujo por Arista
CREATE TABLE RESULTADO_ARISTA (
    id_resultado BIGINT NOT NULL,
    id_arista BIGINT NOT NULL,
    flujo_asignado DECIMAL(12,2) NOT NULL,
    saturada BIT NOT NULL DEFAULT 0,
    CONSTRAINT PK_RESULTADO_ARISTA PRIMARY KEY (id_resultado, id_arista),
    CONSTRAINT FK_RA_RESULTADO FOREIGN KEY (id_resultado) 
        REFERENCES RESULTADO_FLUJO(id_resultado) ON DELETE CASCADE,
    CONSTRAINT FK_RA_ARISTA FOREIGN KEY (id_arista) 
        REFERENCES ARISTA_RED(id_arista),
    CONSTRAINT CK_RA_flujo CHECK (flujo_asignado >= 0)
);

-- SECCION 11: AUDITORIA GENERAL

-- 56. Auditoria Transaccional
CREATE TABLE AUDITORIA (
    id_auditoria BIGINT IDENTITY(1,1),
    id_usuario BIGINT NULL,
    entidad_afectada VARCHAR(60) NOT NULL,
    registro_afectado BIGINT NOT NULL,
    accion VARCHAR(20) NOT NULL,
    valor_anterior NVARCHAR(MAX) NULL,
    valor_nuevo NVARCHAR(MAX) NULL,
    fecha_hora DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
    CONSTRAINT PK_AUDITORIA PRIMARY KEY (id_auditoria),
    CONSTRAINT FK_AUDITORIA_USUARIO FOREIGN KEY (id_usuario) 
        REFERENCES USUARIO(id_usuario),
    CONSTRAINT CK_AUDITORIA_accion CHECK (accion IN ('INSERT', 'UPDATE', 'DELETE'))
);

-- SECCION 12: INDICES NO AGRUPADOS

CREATE NONCLUSTERED INDEX IX_DISPOSITIVO_codigo_qr ON DISPOSITIVO(codigo_qr);
CREATE NONCLUSTERED INDEX IX_DISPOSITIVO_numero_serie ON DISPOSITIVO(numero_serie) WHERE numero_serie IS NOT NULL;
CREATE NONCLUSTERED INDEX IX_DISPOSITIVO_id_modelo ON DISPOSITIVO(id_modelo);
CREATE NONCLUSTERED INDEX IX_DISPOSITIVO_id_lote ON DISPOSITIVO(id_lote);
CREATE NONCLUSTERED INDEX IX_INVENTARIO_centro_disp ON INVENTARIO(id_centro, id_dispositivo);
CREATE NONCLUSTERED INDEX IX_EVALUACION_dispositivo ON EVALUACION_TECNICA(id_dispositivo);
CREATE NONCLUSTERED INDEX IX_HISTORIAL_ESTADO_disp ON HISTORIAL_ESTADO(id_dispositivo, numero_secuencia);
CREATE NONCLUSTERED INDEX IX_ORDEN_TRABAJO_dispositivo ON ORDEN_TRABAJO(id_dispositivo);
CREATE NONCLUSTERED INDEX IX_ORDEN_TRABAJO_responsable ON ORDEN_TRABAJO(id_responsable);
CREATE NONCLUSTERED INDEX IX_AUDITORIA_entidad_fecha ON AUDITORIA(entidad_afectada, fecha_hora DESC);
GO
