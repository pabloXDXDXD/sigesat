-- ============================================================
-- SIGESAT - Sistema de Gestión de Encuestas de Satisfacción
-- Modelo Relacional Final (v4)
-- Empresa: Soluciones DTeam S.U.R.L.
-- ============================================================
-- Características:
-- 1. Especialización IS-A (Pregunta -> Cualitativa/Cuantitativa)
-- 2. Respuestas separadas de la definición (histórico real)
-- 3. Catálogo de opciones para cualitativas + registro de selección
-- ============================================================

DROP TABLE IF EXISTS respuesta_cualitativa;
DROP TABLE IF EXISTS respuesta_aspecto;
DROP TABLE IF EXISTS opcion;
DROP TABLE IF EXISTS aspecto;
DROP TABLE IF EXISTS categoria;
DROP TABLE IF EXISTS cualitativa;
DROP TABLE IF EXISTS cuantitativa;
DROP TABLE IF EXISTS pregunta;
DROP TABLE IF EXISTS encuesta;
DROP TABLE IF EXISTS servicio;
DROP TABLE IF EXISTS cliente;

-- ============================================================
-- 1. ENTIDADES DE NEGOCIO
-- ============================================================

CREATE TABLE cliente (
    cod_revop       TEXT PRIMARY KEY,
    nombre          TEXT NOT NULL,
    tipo            TEXT,           -- estatal, privada, gubernamental
    institucion     TEXT,
    telefono        TEXT,
    correo          TEXT,
    direccion       TEXT
);

CREATE TABLE servicio (
    id_servicio     INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre          TEXT NOT NULL,
    descripcion     TEXT
);

-- ============================================================
-- 2. ENCUESTA (El evento de evaluación)
-- ============================================================

CREATE TABLE encuesta (
    id_encuesta     INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha           DATE NOT NULL,
    estado          TEXT DEFAULT 'pendiente' 
                    CHECK(estado IN ('pendiente', 'completada', 'anulada')),
    cod_revop       TEXT NOT NULL,
    id_servicio     INTEGER NOT NULL,
    FOREIGN KEY (cod_revop) REFERENCES cliente(cod_revop),
    FOREIGN KEY (id_servicio) REFERENCES servicio(id_servicio)
);

-- ============================================================
-- 3. JERARQUÍA DE PREGUNTAS (Especialización IS-A)
-- ============================================================

-- Superclase: Pregunta (contiene lo común)
CREATE TABLE pregunta (
    id_pregunta     INTEGER PRIMARY KEY AUTOINCREMENT,
    texto           TEXT NOT NULL,
    tipo            TEXT NOT NULL CHECK(tipo IN ('cualitativa', 'cuantitativa')),
    id_encuesta     INTEGER NOT NULL,
    FOREIGN KEY (id_encuesta) REFERENCES encuesta(id_encuesta)
);

-- Subclase: Cualitativa (hereda de Pregunta)
CREATE TABLE cualitativa (
    id_pregunta     INTEGER PRIMARY KEY,
    FOREIGN KEY (id_pregunta) REFERENCES pregunta(id_pregunta)
);

-- Subclase: Cuantitativa (hereda de Pregunta)
CREATE TABLE cuantitativa (
    id_pregunta     INTEGER PRIMARY KEY,
    FOREIGN KEY (id_pregunta) REFERENCES pregunta(id_pregunta)
);

-- ============================================================
-- 4. ESTRUCTURA INTERNA DE LAS PREGUNTAS
-- ============================================================

-- Para Cualitativas: Catálogo de opciones posibles
CREATE TABLE opcion (
    id_opcion       INTEGER PRIMARY KEY AUTOINCREMENT,
    texto_opcion    TEXT NOT NULL,
    id_pregunta     INTEGER NOT NULL,
    FOREIGN KEY (id_pregunta) REFERENCES cualitativa(id_pregunta)
);

-- Para Cuantitativas: Agrupación por dimensiones
CREATE TABLE categoria (
    id_categoria    INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre          TEXT NOT NULL,
    id_pregunta     INTEGER NOT NULL,
    FOREIGN KEY (id_pregunta) REFERENCES cuantitativa(id_pregunta)
);

CREATE TABLE aspecto (
    id_aspecto      INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre          TEXT NOT NULL,
    id_categoria    INTEGER NOT NULL,
    FOREIGN KEY (id_categoria) REFERENCES categoria(id_categoria)
);

-- ============================================================
-- 5. RESPUESTAS (Lo que el usuario completa)
-- ============================================================

-- Respuestas Cuantitativas: Notas 1-5 por aspecto
CREATE TABLE respuesta_aspecto (
    id_respuesta    INTEGER PRIMARY KEY AUTOINCREMENT,
    id_encuesta     INTEGER NOT NULL,
    id_aspecto      INTEGER NOT NULL,
    importancia     INTEGER CHECK(importancia BETWEEN 1 AND 5),
    satisfaccion    INTEGER CHECK(satisfaccion BETWEEN 1 AND 5),
    FOREIGN KEY (id_encuesta) REFERENCES encuesta(id_encuesta),
    FOREIGN KEY (id_aspecto) REFERENCES aspecto(id_aspecto),
    UNIQUE(id_encuesta, id_aspecto)
);

-- Respuestas Cualitativas: Selección de opción del catálogo
CREATE TABLE respuesta_cualitativa (
    id_respuesta    INTEGER PRIMARY KEY AUTOINCREMENT,
    id_encuesta     INTEGER NOT NULL,
    id_pregunta     INTEGER NOT NULL,
    id_opcion       INTEGER NOT NULL,
    FOREIGN KEY (id_encuesta) REFERENCES encuesta(id_encuesta),
    FOREIGN KEY (id_pregunta) REFERENCES cualitativa(id_pregunta),
    FOREIGN KEY (id_opcion) REFERENCES opcion(id_opcion),
    UNIQUE(id_encuesta, id_pregunta)
);

-- ============================================================
-- ÍNDICES (Para performance en consultas frecuentes)
-- ============================================================
CREATE INDEX idx_encuesta_cliente ON encuesta(cod_revop);
CREATE INDEX idx_encuesta_servicio ON encuesta(id_servicio);
CREATE INDEX idx_pregunta_encuesta ON pregunta(id_encuesta);
CREATE INDEX idx_opcion_pregunta ON opcion(id_pregunta);
CREATE INDEX idx_categoria_pregunta ON categoria(id_pregunta);
CREATE INDEX idx_aspecto_categoria ON aspecto(id_categoria);
CREATE INDEX idx_respuesta_encuesta ON respuesta_aspecto(id_encuesta);
CREATE INDEX idx_resp_cual_encuesta ON respuesta_cualitativa(id_encuesta);

-- ============================================================
-- DATOS DE EJEMPLO (Para validar el modelo)
-- ============================================================

-- 1. Servicios
INSERT INTO servicio (nombre, descripcion) VALUES
    ('Desarrollo de aplicaciones', 'Diseño y programación de sistemas a medida'),
    ('Soporte técnico', 'Mantenimiento y asistencia técnica'),
    ('Seguridad informática', 'Auditoría y protección de sistemas');

-- 2. Clientes
INSERT INTO cliente (cod_revop, nombre, tipo) VALUES
    ('REV-001', 'Empresa de Telecomunicaciones de Cuba S.A.', 'estatal'),
    ('REV-002', 'Ministerio de Comunicaciones', 'gubernamental');

-- 3. Encuesta (Cliente REV-001 contrata Desarrollo)
INSERT INTO encuesta (fecha, estado, cod_revop, id_servicio) 
VALUES ('2026-05-15', 'completada', 'REV-001', 1);

-- 4. Pregunta Cuantitativa (ID 1)
INSERT INTO pregunta (texto, tipo, id_encuesta) VALUES
    ('Califique del 1 al 5 la importancia y satisfacción de cada aspecto', 'cuantitativa', 1);
INSERT INTO cuantitativa (id_pregunta) VALUES (1);

-- Categorías y Aspectos de la pregunta cuantitativa
INSERT INTO categoria (nombre, id_pregunta) VALUES ('Relación con el Cliente', 1);
INSERT INTO categoria (nombre, id_pregunta) VALUES ('Calidad Técnica', 1);

INSERT INTO aspecto (nombre, id_categoria) VALUES ('Profesionalidad', 1);
INSERT INTO aspecto (nombre, id_categoria) VALUES ('Atención personalizada', 1);
INSERT INTO aspecto (nombre, id_categoria) VALUES ('Fiabilidad del sistema', 2);

-- 5. Preguntas Cualitativas (ID 2 y 3)
INSERT INTO pregunta (texto, tipo, id_encuesta) VALUES
    ('¿Cuál es su nivel general de satisfacción?', 'cualitativa', 1);
INSERT INTO cualitativa (id_pregunta) VALUES (2);

INSERT INTO pregunta (texto, tipo, id_encuesta) VALUES
    ('¿Recomendaría nuestros servicios?', 'cualitativa', 1);
INSERT INTO cualitativa (id_pregunta) VALUES (3);

-- Opciones disponibles para cada pregunta cualitativa
INSERT INTO opcion (texto_opcion, id_pregunta) VALUES
    ('Muy satisfecho', 2), ('Satisfecho', 2), ('Indiferente', 2), ('Insatisfecho', 2);

INSERT INTO opcion (texto_opcion, id_pregunta) VALUES
    ('Seguro que sí', 3), ('No sabe', 3), ('Seguro que no', 3);

-- ============================================================
-- 6. RESPUESTAS DEL USUARIO (Aquí es donde el v3 fallaba)
-- ============================================================

-- Respuestas Cuantitativas (Notas 1-5)
-- El cliente calificó "Profesionalidad" con Imp:5, Sat:4
INSERT INTO respuesta_aspecto (id_encuesta, id_aspecto, importancia, satisfaccion) 
VALUES (1, 1, 5, 4);
-- "Atención personalizada" con Imp:4, Sat:4
INSERT INTO respuesta_aspecto (id_encuesta, id_aspecto, importancia, satisfaccion) 
VALUES (1, 2, 4, 4);
-- "Fiabilidad del sistema" con Imp:5, Sat:5
INSERT INTO respuesta_aspecto (id_encuesta, id_aspecto, importancia, satisfaccion) 
VALUES (1, 3, 5, 5);

-- Respuestas Cualitativas (Selección de opciones)
-- El cliente eligió "Muy satisfecho" (Opción ID 1) para la pregunta 2
INSERT INTO respuesta_cualitativa (id_encuesta, id_pregunta, id_opcion) 
VALUES (1, 2, 1);
-- El cliente eligió "Seguro que sí" (Opción ID 5) para la pregunta 3
INSERT INTO respuesta_cualitativa (id_encuesta, id_pregunta, id_opcion) 
VALUES (1, 3, 5);

-- ============================================================
-- CONSULTAS DE VALIDACIÓN (Para demostrar que funciona)
-- ============================================================

-- Ver todas las respuestas de la encuesta 1
SELECT 
    e.id_encuesta,
    c.nombre as cliente,
    s.nombre as servicio,
    a.nombre as aspecto,
    ra.importancia,
    ra.satisfaccion
FROM respuesta_aspecto ra
JOIN encuesta e ON ra.id_encuesta = e.id_encuesta
JOIN cliente c ON e.cod_revop = c.cod_revop
JOIN servicio s ON e.id_servicio = s.id_servicio
JOIN aspecto a ON ra.id_aspecto = a.id_aspecto
WHERE e.id_encuesta = 1;

-- Ver respuestas cualitativas con la opción elegida
SELECT 
    e.id_encuesta,
    p.texto as pregunta,
    o.texto_opcion as respuesta_elegida
FROM respuesta_cualitativa rc
JOIN encuesta e ON rc.id_encuesta = e.id_encuesta
JOIN pregunta p ON rc.id_pregunta = p.id_pregunta
JOIN opcion o ON rc.id_opcion = o.id_opcion
WHERE e.id_encuesta = 1;
