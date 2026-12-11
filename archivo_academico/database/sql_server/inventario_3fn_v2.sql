-- Variante aditiva para validar la migración en SQL Server sin alterar la entrega histórica.
-- Un equipo puede estar en un centro sin ubicación precisa, o en una ubicación que determina el centro.
SET XACT_ABORT ON;
BEGIN TRANSACTION;
IF EXISTS (SELECT 1 FROM dbo.INVENTARIO i WITH (TABLOCK,HOLDLOCK) JOIN dbo.UBICACION u WITH (HOLDLOCK) ON i.id_ubicacion=u.id_ubicacion
           WHERE i.id_centro<>u.id_centro)
    THROW 50001, 'Hay centros incompatibles con la ubicación: conciliar antes de migrar.', 1;
CREATE TABLE dbo.INVENTARIO_V2 (
    id_inventario bigint PRIMARY KEY,
    id_dispositivo bigint NOT NULL UNIQUE REFERENCES dbo.DISPOSITIVO(id_dispositivo),
    fecha_ingreso datetime2 NOT NULL,
    id_ubicacion bigint NULL REFERENCES dbo.UBICACION(id_ubicacion),
    id_centro_sin_ubicacion bigint NULL REFERENCES dbo.CENTRO_ACOPIO(id_centro),
    CHECK ((id_ubicacion IS NULL AND id_centro_sin_ubicacion IS NOT NULL)
        OR (id_ubicacion IS NOT NULL AND id_centro_sin_ubicacion IS NULL))
);
INSERT dbo.INVENTARIO_V2 (id_inventario,id_dispositivo,fecha_ingreso,id_ubicacion,id_centro_sin_ubicacion)
SELECT id_inventario,id_dispositivo,fecha_ingreso,id_ubicacion,
       CASE WHEN id_ubicacion IS NULL THEN id_centro END
FROM dbo.INVENTARIO WITH (TABLOCK,HOLDLOCK);
COMMIT;
