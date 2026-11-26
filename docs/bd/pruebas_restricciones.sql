-- =============================================================================
-- CompuLab: pruebas de las restricciones de docs/bd/compulab.sql (PostgreSQL 14).
-- Carga datos válidos y luego intenta insertar datos inválidos; cada intento debe
-- rechazarse con su SQLSTATE (23P01 exclusión, 23514 CHECK, 23505 unicidad,
-- P0001 disparador). Toda línea del resultado debe empezar con «OK».
-- Ver docs/diseno/15-base-de-datos.md (sección 15.3).
--
-- Se ejecuta sobre una base vacía recién creada con compulab.sql, por ejemplo en
-- un contenedor desechable (desde la raíz del repositorio; <clave> es cualquier
-- valor de prueba):
--   docker run -d --name compulab-pg14 -e POSTGRES_PASSWORD=<clave> -e POSTGRES_DB=compulab postgres:14
--   (esperar unos segundos a que «docker exec compulab-pg14 pg_isready» responda «accepting connections»)
--   docker exec -i compulab-pg14 psql -U postgres -d compulab -v ON_ERROR_STOP=1 -q < docs/bd/compulab.sql
--   docker exec -i compulab-pg14 psql -U postgres -d compulab -q -tA < docs/bd/pruebas_restricciones.sql
--   docker rm -f compulab-pg14
-- =============================================================================

\set ON_ERROR_STOP 1
SET timezone = 'America/Costa_Rica';

-- Ejecuta una sentencia que debe fallar con un SQLSTATE concreto e informa el resultado.
CREATE FUNCTION pg_temp.debe_fallar(nombre text, sentencia text, codigo text) RETURNS text
LANGUAGE plpgsql AS $$
BEGIN
    EXECUTE sentencia;
    RETURN 'FALLA  ' || nombre || ': se aceptó y debía rechazarse';
EXCEPTION WHEN OTHERS THEN
    IF SQLSTATE = codigo THEN
        RETURN 'OK     ' || nombre || ' (' || SQLSTATE || ')';
    END IF;
    RETURN 'FALLA  ' || nombre || ': ' || SQLSTATE || ' ' || SQLERRM;
END;
$$;

-- Datos válidos ---------------------------------------------------------------
INSERT INTO usuario VALUES ('U-COORD', 'Coordinación', 'coord@tec'), ('U-ANA', 'Ana', 'ana@tec'),
                           ('U-BRUNO', 'Bruno', 'bruno@tec'), ('E-100', 'Luis', 'luis@tec');
INSERT INTO laboratorio VALUES ('LAB-1', 'Laboratorio 1', 'Cartago'), ('LAB-SJ', 'Laboratorio SJ', 'San José');
INSERT INTO rol_usuario VALUES ('U-COORD', 'COORDINADOR_SOPORTE', NULL);
INSERT INTO maquina VALUES ('PC-01', 'LAB-1', 'EN_SERVICIO');
INSERT INTO semestre VALUES ('2026-2', '2026-07-01', '2026-11-30');
INSERT INTO convocatoria (semestre_id, abierta_desde, abierta_hasta, abierta_por)
    VALUES ('2026-2', '2026-06-01', '2026-06-15', 'U-COORD');
INSERT INTO postulacion (convocatoria_id, estudiante_id) VALUES (1, 'U-ANA'), (1, 'U-BRUNO');
INSERT INTO bloque_disponibilidad VALUES (1, 0, '18:00', '23:59');
INSERT INTO asistente (id, estudiante_id, postulacion_id, semestre_id, categoria)
    VALUES ('A-1', 'U-ANA', 1, '2026-2', 'A'), ('A-2', 'U-BRUNO', 2, '2026-2', 'B');
INSERT INTO tope_semanal (asistente_id, minutos, aplica_desde_semana, registrado_por)
    VALUES ('A-1', 600, '2026-07-06', 'U-COORD');
INSERT INTO turno (id, laboratorio_id, asistente_id, franja)
    VALUES ('T-1', 'LAB-1', 'A-1', '[2026-11-16 08:00, 2026-11-16 12:00)');
INSERT INTO turno (id, laboratorio_id, asistente_id, franja)   -- Contiguo: permitido.
    VALUES ('T-2', 'LAB-SJ', 'A-1', '[2026-11-16 12:00, 2026-11-16 14:00)');
INSERT INTO turno (id, laboratorio_id, asistente_id, franja, estado)  -- Sin asignar tras una baja.
    VALUES ('T-3', 'LAB-1', NULL, '[2026-11-17 08:00, 2026-11-17 12:00)', 'SIN_ASIGNAR');
INSERT INTO reserva (id, estudiante_id, maquina_id, laboratorio_id, franja, presentada_en)
    VALUES ('R-1', 'E-100', 'PC-01', 'LAB-1', '[2026-11-16 09:00, 2026-11-16 11:00)', '2026-11-16 09:14');
INSERT INTO marcaje (id, asistente_id, turno_id, entrada) VALUES ('M-1', 'A-1', 'T-1', '2026-11-16 08:00');
INSERT INTO oferta_turno (turno_id, ofrecido_por, vence_en) VALUES ('T-1', 'A-1', '2026-11-15 08:00');
INSERT INTO tarifas_version (vigente_desde, registrado_por, porcentaje_recargo) VALUES ('2026-07-01', 'U-COORD', 0.25);
INSERT INTO tarifa_categoria VALUES (1, 'A', 1500), (1, 'B', 1800);
INSERT INTO cierre_mensual VALUES ('2026-11-01', '2026-12-01 08:00', NULL, 3000.00);
INSERT INTO linea_cierre VALUES ('2026-11-01', 'A-1', 'A', 120, 120, 0, 0, 3000.00);
INSERT INTO linea_cierre_tarifa VALUES ('2026-11-01', 'A-1', '2026-07-01', 1500, 0.25);
INSERT INTO cierre_tope_usado VALUES ('2026-11-01', 'A-1', '2026-11-16', 600);

-- Datos inválidos: cada uno debe rechazarse -----------------------------------
SELECT resultado FROM (VALUES
 (pg_temp.debe_fallar('turno traslapado del mismo asistente en otro laboratorio',
   $q$INSERT INTO turno (id, laboratorio_id, asistente_id, franja) VALUES ('T-X', 'LAB-SJ', 'A-1', '[2026-11-16 11:00, 2026-11-16 13:00)')$q$, '23P01')),
 (pg_temp.debe_fallar('turno asignado sin responsable',
   $q$INSERT INTO turno (id, laboratorio_id, asistente_id, franja) VALUES ('T-X', 'LAB-1', NULL, '[2026-11-18 08:00, 2026-11-18 10:00)')$q$, '23514')),
 (pg_temp.debe_fallar('turno con segundos',
   $q$INSERT INTO turno (id, laboratorio_id, asistente_id, franja) VALUES ('T-X', 'LAB-1', 'A-2', '[2026-11-18 08:00:30, 2026-11-18 10:00)')$q$, '23514')),
 (pg_temp.debe_fallar('reserva de más de 2 horas',
   $q$INSERT INTO reserva (id, estudiante_id, maquina_id, laboratorio_id, franja) VALUES ('R-X', 'E-100', 'PC-01', 'LAB-1', '[2026-11-17 08:00, 2026-11-17 10:01)')$q$, '23514')),
 (pg_temp.debe_fallar('reserva activa traslapada en la misma máquina',
   $q$INSERT INTO reserva (id, estudiante_id, maquina_id, laboratorio_id, franja) VALUES ('R-X', 'U-ANA', 'PC-01', 'LAB-1', '[2026-11-16 10:00, 2026-11-16 12:00)')$q$, '23P01')),
 (pg_temp.debe_fallar('presentarse a los 15 minutos',
   $q$INSERT INTO reserva (id, estudiante_id, maquina_id, laboratorio_id, franja, presentada_en) VALUES ('R-X', 'E-100', 'PC-01', 'LAB-1', '[2026-11-18 08:00, 2026-11-18 09:00)', '2026-11-18 08:15')$q$, '23514')),
 (pg_temp.debe_fallar('dos entradas abiertas del mismo asistente',
   $q$INSERT INTO marcaje (id, asistente_id, turno_id, entrada) VALUES ('M-X', 'A-1', 'T-2', '2026-11-16 12:00')$q$, '23505')),
 (pg_temp.debe_fallar('salida no posterior a la entrada',
   $q$INSERT INTO marcaje (id, asistente_id, turno_id, entrada, salida) VALUES ('M-X', 'A-2', 'T-1', '2026-11-16 08:00', '2026-11-16 08:00')$q$, '23514')),
 (pg_temp.debe_fallar('tope que no empieza en lunes',
   $q$INSERT INTO tope_semanal (asistente_id, minutos, aplica_desde_semana, registrado_por) VALUES ('A-2', 600, '2026-11-17', 'U-COORD')$q$, '23514')),
 (pg_temp.debe_fallar('bloque de disponibilidad con segundos',
   $q$INSERT INTO bloque_disponibilidad VALUES (2, 1, '08:00:30', '10:00')$q$, '23514')),
 (pg_temp.debe_fallar('dos ofertas en curso para el mismo turno',
   $q$INSERT INTO oferta_turno (turno_id, ofrecido_por, vence_en) VALUES ('T-1', 'A-1', '2026-11-15 08:00')$q$, '23505')),
 (pg_temp.debe_fallar('el que ofrece toma su propia oferta',
   $q$UPDATE oferta_turno SET estado = 'TOMADA', tomado_por = 'A-1'$q$, '23514')),
 (pg_temp.debe_fallar('coordinador de laboratorio sin laboratorio',
   $q$INSERT INTO rol_usuario VALUES ('U-ANA', 'COORDINADOR_LABORATORIO', NULL)$q$, '23514')),
 (pg_temp.debe_fallar('cerrar un mes antes de que termine',
   $q$INSERT INTO cierre_mensual VALUES ('2026-12-01', '2026-12-31 23:59', NULL, 0)$q$, '23514')),
 (pg_temp.debe_fallar('segundo cierre del mismo mes',
   $q$INSERT INTO cierre_mensual VALUES ('2026-11-01', '2026-12-02 08:00', NULL, 0)$q$, '23505')),
 (pg_temp.debe_fallar('línea con minutos que no suman',
   $q$INSERT INTO linea_cierre VALUES ('2026-11-01', 'A-2', 'B', 120, 100, 10, 0, 10.00)$q$, '23514')),
 (pg_temp.debe_fallar('modificar una línea de un mes cerrado',
   $q$UPDATE linea_cierre SET monto = 1 WHERE asistente_id = 'A-1'$q$, 'P0001')),
 (pg_temp.debe_fallar('borrar un mes cerrado',
   $q$DELETE FROM cierre_mensual$q$, 'P0001'))
) AS pruebas (resultado);

-- Una reserva cancelada deja de ocupar la máquina.
UPDATE reserva SET estado = 'CANCELADA', presentada_en = NULL WHERE id = 'R-1';
INSERT INTO reserva (id, estudiante_id, maquina_id, laboratorio_id, franja)
    VALUES ('R-2', 'U-ANA', 'PC-01', 'LAB-1', '[2026-11-16 10:00, 2026-11-16 12:00)');
SELECT 'OK     reserva cancelada libera la máquina' AS resultado;
