-- =============================================================================
-- CompuLab: esquema de base de datos para PostgreSQL 14 (solo diseño).
-- El núcleo ejecutable no se conecta a la base de datos; este script documenta
-- cómo se persistiría el modelo y cómo se protegen las reglas ante concurrencia
-- (ADR-006). Ver docs/diseno/15-base-de-datos.md.
--
-- Convenciones:
--   * Toda fecha y hora es timestamptz; la base trabaja en America/Costa_Rica.
--   * Los intervalos de tiempo son tstzrange semiabiertos '[)'.
--   * Identificadores de texto: coinciden con los del dominio (T-0001, R-0001…)
--     y con el identificador del directorio institucional para las personas.
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS btree_gist;  -- Igualdad + traslape en una misma restricción EXCLUDE.

SET timezone = 'America/Costa_Rica';
-- En el despliegue: ALTER DATABASE compulab SET timezone TO 'America/Costa_Rica';

-- -----------------------------------------------------------------------------
-- Personas, roles y estructura física
-- -----------------------------------------------------------------------------

CREATE TABLE usuario (
    id          text PRIMARY KEY,                -- Identificador del directorio institucional.
    nombre      text NOT NULL CHECK (btrim(nombre) <> ''),
    correo      text NOT NULL UNIQUE
);

CREATE TABLE laboratorio (
    id          text PRIMARY KEY,
    nombre      text NOT NULL CHECK (btrim(nombre) <> ''),
    campus      text NOT NULL CHECK (btrim(campus) <> '')
);

-- Coordinador de soporte: laboratorio_id nulo (ve todos). Coordinador de laboratorio: el suyo.
CREATE TABLE rol_usuario (
    usuario_id     text NOT NULL REFERENCES usuario (id),
    rol            text NOT NULL CHECK (rol IN ('COORDINADOR_SOPORTE', 'COORDINADOR_LABORATORIO')),
    laboratorio_id text REFERENCES laboratorio (id),
    PRIMARY KEY (usuario_id, rol),
    CHECK ((rol = 'COORDINADOR_SOPORTE') = (laboratorio_id IS NULL))
);

CREATE TABLE maquina (
    id             text PRIMARY KEY,
    laboratorio_id text NOT NULL REFERENCES laboratorio (id),
    estado         text NOT NULL DEFAULT 'EN_SERVICIO'
                   CHECK (estado IN ('EN_SERVICIO', 'FUERA_DE_SERVICIO'))
);

-- Historial de servicio para el reporte de máquinas fuera de servicio por semana (RF-29).
CREATE TABLE maquina_fuera_de_servicio (
    maquina_id     text NOT NULL REFERENCES maquina (id),
    periodo        tstzrange NOT NULL,           -- Abierto hacia arriba mientras no se repare.
    reportado_por  text NOT NULL REFERENCES usuario (id),
    reparado_por   text REFERENCES usuario (id),
    PRIMARY KEY (maquina_id, periodo),
    EXCLUDE USING gist (maquina_id WITH =, periodo WITH &&)
);

-- -----------------------------------------------------------------------------
-- Reclutamiento (diseño)
-- -----------------------------------------------------------------------------

CREATE TABLE semestre (
    id            text PRIMARY KEY,              -- Por ejemplo '2026-2'.
    fecha_inicio  date NOT NULL,
    fecha_fin     date NOT NULL,
    CHECK (fecha_fin >= fecha_inicio)
);

CREATE TABLE convocatoria (
    id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    semestre_id   text NOT NULL UNIQUE REFERENCES semestre (id),   -- Una por semestre.
    abierta_desde timestamptz NOT NULL,
    abierta_hasta timestamptz NOT NULL,
    abierta_por   text NOT NULL REFERENCES usuario (id),
    CHECK (abierta_hasta > abierta_desde)
);

CREATE TABLE postulacion (
    id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    convocatoria_id bigint NOT NULL REFERENCES convocatoria (id),
    estudiante_id   text NOT NULL REFERENCES usuario (id),
    estado          text NOT NULL DEFAULT 'RECIBIDA'
                    CHECK (estado IN ('RECIBIDA', 'EN_ENTREVISTA', 'ADMITIDA', 'RECHAZADA')),
    registrada_en   timestamptz NOT NULL DEFAULT now(),
    UNIQUE (convocatoria_id, estudiante_id)      -- Un rechazado puede postularse en otra convocatoria.
);

-- Disponibilidad declarada: 0 = lunes … 6 = domingo, como BloqueDisponibilidad.
CREATE TABLE bloque_disponibilidad (
    postulacion_id bigint   NOT NULL REFERENCES postulacion (id) ON DELETE CASCADE,
    dia_semana     smallint NOT NULL CHECK (dia_semana BETWEEN 0 AND 6),
    hora_inicio    time     NOT NULL,
    hora_fin       time     NOT NULL,           -- 23:59 significa «hasta el fin del día» (ADR-010).
    PRIMARY KEY (postulacion_id, dia_semana, hora_inicio),
    CHECK (hora_fin > hora_inicio),
    CHECK (EXTRACT(SECOND FROM hora_inicio) = 0 AND EXTRACT(SECOND FROM hora_fin) = 0)
);

CREATE TABLE postulacion_laboratorio (
    postulacion_id bigint NOT NULL REFERENCES postulacion (id) ON DELETE CASCADE,
    laboratorio_id text   NOT NULL REFERENCES laboratorio (id),
    PRIMARY KEY (postulacion_id, laboratorio_id)
);

CREATE TABLE entrevista (
    id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    postulacion_id  bigint NOT NULL REFERENCES postulacion (id),
    entrevistador_id text  NOT NULL REFERENCES usuario (id),
    realizada_en    timestamptz NOT NULL,
    resultado       text NOT NULL CHECK (btrim(resultado) <> '')
);

-- -----------------------------------------------------------------------------
-- Asistentes y topes
-- -----------------------------------------------------------------------------

CREATE TABLE asistente (
    id             text PRIMARY KEY,
    estudiante_id  text   NOT NULL REFERENCES usuario (id),
    postulacion_id bigint NOT NULL UNIQUE REFERENCES postulacion (id),  -- Su disponibilidad declarada.
    semestre_id    text   NOT NULL REFERENCES semestre (id),
    categoria      text   NOT NULL CHECK (categoria IN ('A', 'B')),
    estado         text   NOT NULL DEFAULT 'ACTIVO'
                   CHECK (estado IN ('ACTIVO', 'RENUNCIO', 'DADO_DE_BAJA')),
    estado_desde   timestamptz NOT NULL DEFAULT now(),
    UNIQUE (estudiante_id, semestre_id)
);

-- Versiones del tope (TopeSemanalVigente). Nunca se actualizan: una corrección es una fila nueva.
CREATE TABLE tope_semanal (
    asistente_id        text    NOT NULL REFERENCES asistente (id),
    minutos             integer NOT NULL CHECK (minutos > 0),
    aplica_desde_semana date    NOT NULL CHECK (EXTRACT(ISODOW FROM aplica_desde_semana) = 1),
    registrado_en       timestamptz NOT NULL DEFAULT now(),
    registrado_por      text NOT NULL REFERENCES usuario (id),
    PRIMARY KEY (asistente_id, aplica_desde_semana, registrado_en)
);

-- -----------------------------------------------------------------------------
-- Horario, cambios de turno y marcajes
-- -----------------------------------------------------------------------------

CREATE TABLE turno (
    id             text PRIMARY KEY,
    laboratorio_id text NOT NULL REFERENCES laboratorio (id),
    asistente_id   text REFERENCES asistente (id),
    franja         tstzrange NOT NULL,
    estado         text NOT NULL DEFAULT 'ASIGNADO'
                   CHECK (estado IN ('ASIGNADO', 'SIN_ASIGNAR')),
    cobertura      text NOT NULL DEFAULT 'PENDIENTE'
                   CHECK (cobertura IN ('PENDIENTE', 'CUBIERTO', 'NO_CUBIERTO')),
    aceptado_fuera_de_disponibilidad boolean NOT NULL DEFAULT false,
    -- Un turno asignado tiene exactamente un responsable; queda sin asignar solo tras una baja (RF-06).
    CHECK ((estado = 'ASIGNADO') = (asistente_id IS NOT NULL)),
    CHECK (NOT isempty(franja) AND lower_inc(franja) AND NOT upper_inc(franja)),
    CHECK (date_trunc('minute', lower(franja)) = lower(franja)
           AND date_trunc('minute', upper(franja)) = upper(franja)),
    -- RF-09: ningún asistente con dos turnos traslapados, en cualquier laboratorio o campus.
    CONSTRAINT turno_sin_traslape_por_asistente
        EXCLUDE USING gist (asistente_id WITH =, franja WITH &&) WHERE (asistente_id IS NOT NULL)
);

CREATE INDEX turno_laboratorio_franja ON turno USING gist (laboratorio_id, franja);  -- Apertura (RF-21).

CREATE TABLE oferta_turno (
    id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    turno_id      text NOT NULL REFERENCES turno (id),
    ofrecido_por  text NOT NULL REFERENCES asistente (id),
    tomado_por    text REFERENCES asistente (id),
    estado        text NOT NULL DEFAULT 'ABIERTA'
                  CHECK (estado IN ('ABIERTA', 'RETIRADA', 'TOMADA', 'APROBADA', 'RECHAZADA', 'VENCIDA')),
    creada_en     timestamptz NOT NULL DEFAULT now(),
    vence_en      timestamptz NOT NULL,          -- 24 h antes del inicio del turno (RF-17).
    resuelta_por  text REFERENCES usuario (id),
    resuelta_en   timestamptz,
    CHECK ((estado IN ('TOMADA', 'APROBADA', 'RECHAZADA')) = (tomado_por IS NOT NULL)),
    CHECK (tomado_por IS DISTINCT FROM ofrecido_por)
);

-- Una sola oferta en curso por turno.
CREATE UNIQUE INDEX oferta_turno_en_curso ON oferta_turno (turno_id) WHERE estado IN ('ABIERTA', 'TOMADA');

CREATE TABLE marcaje (
    id            text PRIMARY KEY,
    asistente_id  text NOT NULL REFERENCES asistente (id),
    turno_id      text NOT NULL REFERENCES turno (id),
    entrada       timestamptz NOT NULL,
    salida        timestamptz,
    corregido_por text REFERENCES usuario (id),  -- CU-19: corrección de una entrada sin salida.
    corregido_en  timestamptz,
    CHECK (salida IS NULL OR salida > entrada),
    CHECK (date_trunc('minute', entrada) = entrada),
    CHECK (salida IS NULL OR date_trunc('minute', salida) = salida),
    CHECK ((corregido_por IS NULL) = (corregido_en IS NULL))
);

-- Un asistente no puede tener dos entradas abiertas a la vez.
CREATE UNIQUE INDEX marcaje_abierto_por_asistente ON marcaje (asistente_id) WHERE salida IS NULL;
CREATE INDEX marcaje_por_entrada ON marcaje (entrada);

-- -----------------------------------------------------------------------------
-- Reservas
-- -----------------------------------------------------------------------------

CREATE TABLE reserva (
    id             text PRIMARY KEY,
    estudiante_id  text NOT NULL REFERENCES usuario (id),
    maquina_id     text NOT NULL REFERENCES maquina (id),
    laboratorio_id text NOT NULL REFERENCES laboratorio (id),
    franja         tstzrange NOT NULL,
    estado         text NOT NULL DEFAULT 'ACTIVA' CHECK (estado IN ('ACTIVA', 'VENCIDA', 'CANCELADA')),
    presentada_en  timestamptz,
    creada_en      timestamptz NOT NULL DEFAULT now(),
    CHECK (NOT isempty(franja) AND lower_inc(franja) AND NOT upper_inc(franja)),
    CHECK (upper(franja) - lower(franja) <= interval '2 hours'),                 -- RF-24.
    CHECK (presentada_en IS NULL OR (estado <> 'VENCIDA'
           AND presentada_en >= lower(franja)
           AND presentada_en < lower(franja) + interval '15 minutes')),           -- RF-26.
    -- Una máquina no tiene dos reservas activas traslapadas.
    CONSTRAINT reserva_sin_traslape_por_maquina
        EXCLUDE USING gist (maquina_id WITH =, franja WITH &&) WHERE (estado = 'ACTIVA')
);

CREATE INDEX reserva_estudiante_franja ON reserva USING gist (estudiante_id, franja);

-- -----------------------------------------------------------------------------
-- Tarifas y cierre mensual
-- -----------------------------------------------------------------------------

-- Versiones de TarifasVigentes; nunca se actualizan.
CREATE TABLE tarifas_version (
    id                 bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    vigente_desde      date NOT NULL,
    registrado_en      timestamptz NOT NULL DEFAULT now(),
    registrado_por     text NOT NULL REFERENCES usuario (id),
    porcentaje_recargo numeric(6, 4) NOT NULL CHECK (porcentaje_recargo >= 0),  -- 0.2500 = 25 %.
    UNIQUE (vigente_desde, registrado_en)
);

CREATE TABLE tarifa_categoria (
    version_id      bigint NOT NULL REFERENCES tarifas_version (id),
    categoria       text   NOT NULL CHECK (categoria IN ('A', 'B')),
    tarifa_por_hora numeric(12, 2) NOT NULL CHECK (tarifa_por_hora > 0),
    PRIMARY KEY (version_id, categoria)
);

CREATE TABLE cierre_mensual (
    periodo     date PRIMARY KEY CHECK (EXTRACT(DAY FROM periodo) = 1),  -- Primer día del mes cerrado.
    cerrado_en  timestamptz NOT NULL,
    cerrado_por text REFERENCES usuario (id),     -- Nulo si lo cerró el proceso programado.
    total       numeric(14, 2) NOT NULL CHECK (total >= 0),
    CHECK (cerrado_en >= (periodo + interval '1 month'))
);

CREATE TABLE linea_cierre (
    periodo             date NOT NULL REFERENCES cierre_mensual (periodo),
    asistente_id        text NOT NULL REFERENCES asistente (id),
    categoria           text NOT NULL CHECK (categoria IN ('A', 'B')),
    minutos_trabajados  integer NOT NULL CHECK (minutos_trabajados > 0),
    minutos_pagables    integer NOT NULL CHECK (minutos_pagables >= 0),
    minutos_no_pagables integer NOT NULL CHECK (minutos_no_pagables >= 0),
    minutos_con_recargo integer NOT NULL CHECK (minutos_con_recargo >= 0),
    monto               numeric(12, 2) NOT NULL CHECK (monto >= 0),
    PRIMARY KEY (periodo, asistente_id),
    CHECK (minutos_pagables + minutos_no_pagables = minutos_trabajados),
    CHECK (minutos_con_recargo <= minutos_pagables)
);

-- Instantánea (ADR-005): copia de los valores, no referencia a la configuración vigente.
CREATE TABLE linea_cierre_tarifa (
    periodo            date NOT NULL,
    asistente_id       text NOT NULL,
    vigente_desde      date NOT NULL,
    tarifa_por_hora    numeric(12, 2) NOT NULL,
    porcentaje_recargo numeric(6, 4)  NOT NULL,
    PRIMARY KEY (periodo, asistente_id, vigente_desde),
    FOREIGN KEY (periodo, asistente_id) REFERENCES linea_cierre (periodo, asistente_id)
);

CREATE TABLE cierre_tope_usado (
    periodo      date    NOT NULL REFERENCES cierre_mensual (periodo),
    asistente_id text    NOT NULL REFERENCES asistente (id),
    semana       date    NOT NULL CHECK (EXTRACT(ISODOW FROM semana) = 1),
    minutos      integer NOT NULL CHECK (minutos > 0),
    PRIMARY KEY (periodo, asistente_id, semana)
);

-- Un mes cerrado no se vuelve a calcular ni se corrige (enunciado): se prohíbe UPDATE y DELETE.
CREATE FUNCTION impedir_cambios_en_cierre() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'Un mes cerrado no se modifica (tabla %).', TG_TABLE_NAME;
END;
$$;

CREATE TRIGGER cierre_mensual_inmutable BEFORE UPDATE OR DELETE ON cierre_mensual
    FOR EACH ROW EXECUTE FUNCTION impedir_cambios_en_cierre();
CREATE TRIGGER linea_cierre_inmutable BEFORE UPDATE OR DELETE ON linea_cierre
    FOR EACH ROW EXECUTE FUNCTION impedir_cambios_en_cierre();
CREATE TRIGGER linea_cierre_tarifa_inmutable BEFORE UPDATE OR DELETE ON linea_cierre_tarifa
    FOR EACH ROW EXECUTE FUNCTION impedir_cambios_en_cierre();
CREATE TRIGGER cierre_tope_usado_inmutable BEFORE UPDATE OR DELETE ON cierre_tope_usado
    FOR EACH ROW EXECUTE FUNCTION impedir_cambios_en_cierre();

-- -----------------------------------------------------------------------------
-- Notificaciones pendientes (bandeja de salida)
-- -----------------------------------------------------------------------------

-- El caso de uso inserta el aviso en la misma transacción; el trabajador lo envía (ADR-008).
CREATE TABLE notificacion (
    id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    destinatario_id text NOT NULL REFERENCES usuario (id),
    mensaje        text NOT NULL,
    creada_en      timestamptz NOT NULL DEFAULT now(),
    enviada_en     timestamptz
);

CREATE INDEX notificacion_pendiente ON notificacion (creada_en) WHERE enviada_en IS NULL;
