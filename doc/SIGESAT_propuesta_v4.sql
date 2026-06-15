-- ============================================================
-- SIGESAT - Propuesta de Modelo Híbrido (v4)
--
-- Principio: separar "estructura del formulario" de "respuestas del usuario"
-- Sin IS-A, sin encuestas configurables. Simple y defendible académicamente.
-- ============================================================

DROP TABLE IF EXISTS respuesta_cualitativa;
DROP TABLE IF EXISTS respuesta;
DROP TABLE IF EXISTS encuesta;
DROP TABLE IF EXISTS opciones_base;
DROP TABLE IF EXISTS preguntas_base;
DROP TABLE IF EXISTS aspecto;
DROP TABLE IF EXISTS dimension;
DROP TABLE IF EXISTS servicio;
DROP TABLE IF EXISTS cliente;
DROP TABLE IF EXISTS usuario;

-- ============================================================
-- BLOQUE 1: ESTRUCTURA DEL FORMULARIO (no cambia por encuesta)
-- ============================================================

-- 1. Dimensiones de evaluación (3 fijas)
CREATE TABLE dimension (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre      TEXT NOT NULL,
    orden       INTEGER NOT NULL DEFAULT 0
);

-- 2. Aspectos de evaluación (9 fijos, pertenecen a una dimensión)
CREATE TABLE aspecto (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre      TEXT NOT NULL,
    dimension_id INTEGER NOT NULL,
    orden       INTEGER NOT NULL DEFAULT 0,
    activo      INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (dimension_id) REFERENCES dimension(id)
);

-- 3. Preguntas del formulario (7 fijas)
CREATE TABLE preguntas_base (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    texto       TEXT NOT NULL,
    tipo        TEXT NOT NULL CHECK(tipo IN ('cuantitativa', 'cualitativa')),
    orden       INTEGER NOT NULL DEFAULT 0,
    dimension_id INTEGER,  -- NULL para cualitativas generales
    FOREIGN KEY (dimension_id) REFERENCES dimension(id)
);

-- 4. Opciones predefinidas para preguntas cualitativas
CREATE TABLE opciones_base (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    pregunta_id INTEGER NOT NULL,
    texto       TEXT NOT NULL,
    orden       INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (pregunta_id) REFERENCES preguntas_base(id)
);

-- ============================================================
-- BLOQUE 2: DATOS DE NEGOCIO
-- ============================================================

-- 5. Usuarios del sistema
CREATE TABLE usuario (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    username        TEXT UNIQUE NOT NULL,
    password_hash   TEXT NOT NULL,
    rol             TEXT NOT NULL DEFAULT 'mercadotecnia',
    creado_en       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 6. Clientes
CREATE TABLE cliente (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo_revop TEXT UNIQUE NOT NULL,
    nombre      TEXT NOT NULL,
    tipo        TEXT NOT NULL,
    institucion TEXT,
    telefono    TEXT,
    correo      TEXT,
    direccion   TEXT,
    activo      INTEGER NOT NULL DEFAULT 1,
    creado_en   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 7. Servicios ofrecidos
CREATE TABLE servicio (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre      TEXT NOT NULL,
    descripcion TEXT
);

-- ============================================================
-- BLOQUE 3: ENCUESTAS Y RESPUESTAS (datos que se acumulan)
-- ============================================================

-- 8. Encuestas realizadas
CREATE TABLE encuesta (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id      INTEGER NOT NULL,
    servicio_id     INTEGER NOT NULL,
    fecha_aplicacion DATE NOT NULL,
    estado          TEXT NOT NULL DEFAULT 'pendiente'
                    CHECK(estado IN ('pendiente', 'completada', 'anulada')),
    creado_en       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (cliente_id) REFERENCES cliente(id),
    FOREIGN KEY (servicio_id) REFERENCES servicio(id)
);

-- 9. Respuestas cuantitativas (calificación 1-5 por aspecto)
CREATE TABLE respuesta (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    encuesta_id     INTEGER NOT NULL,
    aspecto_id      INTEGER NOT NULL,
    cal_importancia INTEGER NOT NULL CHECK(cal_importancia BETWEEN 1 AND 5),
    cal_satisfaccion INTEGER NOT NULL CHECK(cal_satisfaccion BETWEEN 1 AND 5),
    creado_en       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (encuesta_id) REFERENCES encuesta(id),
    FOREIGN KEY (aspecto_id) REFERENCES aspecto(id),
    UNIQUE(encuesta_id, aspecto_id)
);

-- 10. Respuestas cualitativas (opción elegida + texto libre)
CREATE TABLE respuesta_cualitativa (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    encuesta_id         INTEGER NOT NULL,
    pregunta_id         INTEGER NOT NULL,
    opcion_id           INTEGER,  -- NULL si es campo abierto (sugerencias)
    texto_libre         TEXT,     -- Para sugerencias u observaciones
    creado_en           DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (encuesta_id) REFERENCES encuesta(id),
    FOREIGN KEY (pregunta_id) REFERENCES preguntas_base(id),
    FOREIGN KEY (opcion_id) REFERENCES opciones_base(id),
    UNIQUE(encuesta_id, pregunta_id)
);

-- ============================================================
-- INDICES
-- ============================================================
CREATE INDEX idx_encuesta_cliente    ON encuesta(cliente_id);
CREATE INDEX idx_encuesta_servicio   ON encuesta(servicio_id);
CREATE INDEX idx_encuesta_estado     ON encuesta(estado);
CREATE INDEX idx_respuesta_encuesta  ON respuesta(encuesta_id);
CREATE INDEX idx_respuesta_aspecto   ON respuesta(aspecto_id);
CREATE INDEX idx_aspecto_dimension   ON aspecto(dimension_id);
CREATE INDEX idx_preguntas_tipo      ON preguntas_base(tipo);
CREATE INDEX idx_opciones_pregunta   ON opciones_base(pregunta_id);
CREATE INDEX idx_resp_cual_encuesta  ON respuesta_cualitativa(encuesta_id);

-- ============================================================
-- DATOS INICIALES
-- ============================================================

-- Dimensiones
INSERT INTO dimension (nombre, orden) VALUES
    ('Relación con el Cliente', 1),
    ('Cumplimiento del Contrato', 2),
    ('Calidad Técnica del Servicio', 3);

-- Aspectos
INSERT INTO aspecto (nombre, dimension_id, orden) VALUES
    -- Dim 1: Relación con el Cliente
    ('Profesionalidad del personal', 1, 1),
    ('Atención personalizada', 1, 2),
    ('Viabilidad de la solicitud', 1, 3),
    ('Prontitud en la respuesta', 1, 4),
    -- Dim 2: Cumplimiento del Contrato
    ('Tiempo de respuesta', 2, 1),
    ('Cumplimiento de las exigencias', 2, 2),
    ('Cumplimiento del cronograma', 2, 3),
    ('Posibilidad de nueva solicitud', 2, 4),
    -- Dim 3: Calidad Técnica
    ('Fiabilidad de la información', 3, 1),
    ('Experiencia del equipo', 3, 2),
    ('Calidad y responsabilidad', 3, 3),
    ('Aplicación de normas y procedimientos', 3, 4);

-- Preguntas del formulario
-- Pregunta 1: Cuantitativa (la de calificar aspectos)
INSERT INTO preguntas_base (texto, tipo, orden, dimension_id) VALUES
    ('Califique del 1 al 5 la importancia y satisfacción de cada aspecto', 'cuantitativa', 1, NULL);

-- Preguntas 2-7: Cualitativas
INSERT INTO preguntas_base (texto, tipo, orden) VALUES
    ('Motivo de elección de la entidad', 'cualitativa', 2),
    ('Nivel general de satisfacción', 'cualitativa', 3),
    ('Comparación con expectativas', 'cualitativa', 4),
    ('Intención de recompra', 'cualitativa', 5),
    ('Recomendación a otras entidades', 'cualitativa', 6),
    ('Sugerencias de mejora y propuestas de nuevos servicios', 'cualitativa', 7);

-- Opciones predefinidas para cada pregunta cualitativa
-- Pregunta 2: Motivo de elección
INSERT INTO opciones_base (pregunta_id, texto, orden) VALUES
    (2, 'Mejor servicio', 1),
    (2, 'Menor precio', 2),
    (2, 'Mayor profesionalidad', 3),
    (2, 'Único centro', 4),
    (2, 'Otros', 5);

-- Pregunta 3: Nivel de satisfacción
INSERT INTO opciones_base (pregunta_id, texto, orden) VALUES
    (3, 'Muy satisfecho', 1),
    (3, 'Satisfecho', 2),
    (3, 'Indiferente', 3),
    (3, 'Insatisfecho', 4),
    (3, 'Poco satisfecho', 5);

-- Pregunta 4: Comparación con expectativas
INSERT INTO opciones_base (pregunta_id, texto, orden) VALUES
    (4, 'Mucho mejor', 1),
    (4, 'Algo mejor', 2),
    (4, 'Tal como esperaba', 3),
    (4, 'Algo peor', 4),
    (4, 'Mucho peor', 5);

-- Pregunta 5: Intención de recompra
INSERT INTO opciones_base (pregunta_id, texto, orden) VALUES
    (5, 'Seguro que sí', 1),
    (5, 'No sabe', 2),
    (5, 'Seguro que no', 3);

-- Pregunta 6: Recomendación
INSERT INTO opciones_base (pregunta_id, texto, orden) VALUES
    (6, 'Seguro que sí', 1),
    (6, 'No sabe', 2),
    (6, 'Seguro que no', 3);

-- Pregunta 7: Sugerencias → sin opciones (campo abierto)

-- Servicios
INSERT INTO servicio (nombre, descripcion) VALUES
    ('Desarrollo de aplicaciones', 'Diseño y programación de sistemas a medida'),
    ('Despliegue de sistemas', 'Instalación y puesta en producción'),
    ('Seguridad informática', 'Auditoría y protección de sistemas'),
    ('Soporte técnico', 'Mantenimiento y asistencia técnica');

-- Usuario admin (password: admin123)
INSERT INTO usuario (username, password_hash, rol) VALUES
    ('admin', 'scrypt:32768:8:1$abc123$dummy', 'administrador');

-- ============================================================
-- FIN DEL SCRIPT
-- ============================================================
