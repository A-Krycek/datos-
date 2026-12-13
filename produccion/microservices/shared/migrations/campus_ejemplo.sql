-- Escenario académico en kg/semana. Solo se carga en una red vacía.
WITH campus(origen, destino, capacidad, limite) AS (
    VALUES
        ('SUPER_FUENTE', 'CAMPUS_MATRIZ', 5000, NULL),
        ('SUPER_FUENTE', 'CAMPUS_GRANADOS', 1500, NULL),
        ('CAMPUS_MATRIZ', 'TALLER_LAB300', 1200, NULL),
        ('CAMPUS_GRANADOS', 'TALLER_LAB300', 800, NULL),
        ('CAMPUS_MATRIZ', 'GESTOR_RECICLAJE', 1500, 400),
        ('TALLER_LAB300', 'GESTOR_RECICLAJE', 1000, NULL),
        ('TALLER_LAB300', 'FUNDACION_SOCIAL', 600, NULL),
        ('GESTOR_RECICLAJE', 'SUPER_SUMIDERO', 10000, NULL),
        ('FUNDACION_SOCIAL', 'SUPER_SUMIDERO', 1000, NULL)
)
INSERT INTO arista_red
    (codigo_origen, codigo_destino, capacidad_max_kg, limite_contingencia_kg, es_ejemplo)
SELECT origen, destino, capacidad, limite, 1 FROM campus
WHERE NOT EXISTS (SELECT 1 FROM arista_red);
