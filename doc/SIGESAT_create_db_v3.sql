-- ============================================================
-- SIGESAT - Sistema de Gestion de Encuestas de Satisfaccion
-- del Cliente
--
-- Script de creacion de base de datos SQLite (v3)
-- Basado en el MER corregido y su transformacion a MR
--
-- CORRECCIONES APLICADAS AL MER ORIGINAL:
--   1. Ternaria Cliente-Servicio-Encuesta → dos 1:N (FKs en Encuesta)
--   2. Cliente-Servicio 1:1 → eliminada (N:M implicita via Encuesta)
--   3. Encuesta-Pregunta N:M → 1:N (FK en Pregunta)
--   4. Cualitativa-Categoria → Cuantitativa-Categoria (error de nombre)
--   5. Cuantitativa-Categoria N:M → 1:N (FK en Categoria)
--   6. Categoria-Aspecto N:M → 1:N (FK en Aspecto)
--   7. Opcion multivaluado → entidad separada con Cualitativa(1)──<Opcion(N)
--
-- Empresa: Soluciones DTeam S.U.R.L.
-- Fecha: Mayo 2026
-- ============================================================

-- Eliminar tablas si existen (para facilitar pruebas)
DROP TABLE IF EXISTS opcion;
DROP TABLE IF EXISTS aspecto;
DROP TABLE IF EXISTS categoria;
DROP TABLE IF EXISTS cuantitativa;
DROP TABLE IF EXISTS cualitativa;
DROP TABLE IF EXISTS pregunta;
DROP TABLE IF EXISTS encuesta;
DROP TABLE IF EXISTS servicio;
DROP TABLE IF EXISTS cliente;

-- ============================================================
-- MODELO RELACIONAL (MR) TRANSFORMADO
-- ============================================================
--
-- Entidades del MER → Tablas del MR:
--
--   Cliente    (cod_revop PK, nombre)
--   Servicio   (id PK, nombre)
--   Encuesta   (id PK, descrip., fecha,
--               cod_revop FK→Cliente,
--               id_servicio FK→Servicio)
--   Pregunta   (# PK, descripc,
--               id_encuesta FK→Encuesta,
--               tipo)                  -- discriminador IS-A
--   Cualitativa  (# PK FK→Pregunta)   -- IS-A Pregunta
--   Opcion       (id PK, # FK→Cualitativa, opcion)  -- multivaluado
--   Cuantitativa (# PK FK→Pregunta)   -- IS-A Pregunta
--   Categoria    (id PK, nombre, # FK→Cuantitativa)  -- 1:N
--   Aspecto      (id PK, Imp., Satisf., id_categoria FK→Categoria)  -- 1:N
--
-- Relaciones transformadas (sin tablas de union):
--   Cliente(1)──<Encuesta(N)         → cod_revop FK en Encuesta
--   Servicio(1)──<Encuesta(N)        → id_servicio FK en Encuesta
--   Encuesta(1)──<Pregunta(N)        → id_encuesta FK en Pregunta
--   Pregunta──IS-A──Cualitativa      → PK=FK en Cualitativa
--   Pregunta──IS-A──Cuantitativa     → PK=FK en Cuantitativa
--   Cualitativa(1)──<Opcion(N)       → # FK en Opcion
--   Cuantitativa(1)──<Categoria(N)   → # FK en Categoria
--   Categoria(1)──<Aspecto(N)        → id_categoria FK en Aspecto
--
-- ============================================================

-- ============================================================
-- 1. Cliente
-- ============================================================
-- MER: Cliente (cod_revop PK, nombre)
CREATE TABLE cliente (
    cod_revop    TEXT    PRIMARY KEY,       -- Codigo REVOP del cliente
    nombre       TEXT    NOT NULL           -- Nombre o razon social
);

-- ============================================================
-- 2. Servicio
-- ============================================================
-- MER: Servicio (id PK, nombre)
CREATE TABLE servicio (
    id_servicio  INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre       TEXT    NOT NULL           -- Nombre del servicio
);

-- ============================================================
-- 3. Encuesta
-- ============================================================
-- MER:  Encuesta (id PK, descrip., fecha)
-- CORR: La ternaria se reemplaza por dos 1:N:
--       cod_revop FK→Cliente, id_servicio FK→Servicio
CREATE TABLE encuesta (
    id_encuesta      INTEGER PRIMARY KEY AUTOINCREMENT,
    descrip          TEXT,                      -- Descripcion de la encuesta
    fecha            DATE,                      -- Fecha de aplicacion
    cod_revop        TEXT    NOT NULL,          -- FK → Cliente
    id_servicio      INTEGER NOT NULL,          -- FK → Servicio
    FOREIGN KEY (cod_revop)   REFERENCES cliente(cod_revop),
    FOREIGN KEY (id_servicio) REFERENCES servicio(id_servicio)
);

-- ============================================================
-- 4. Pregunta
-- ============================================================
-- MER:  Pregunta (# PK, descripc)
-- CORR: Encuesta-Pregunta de N:M → 1:N → FK id_encuesta en Pregunta
--       Se agrega campo "tipo" como discriminador de la especializacion IS-A
CREATE TABLE pregunta (
    id_pregunta   INTEGER PRIMARY KEY AUTOINCREMENT,
    descripc      TEXT    NOT NULL,             -- Texto de la pregunta
    id_encuesta   INTEGER NOT NULL,             -- FK → Encuesta
    tipo          TEXT    NOT NULL
                  CHECK(tipo IN ('cualitativa', 'cuantitativa')),
                  -- Discriminador: indica si la pregunta es cualitativa o cuantitativa
    FOREIGN KEY (id_encuesta) REFERENCES encuesta(id_encuesta)
);

-- ============================================================
-- 5. Cualitativa
-- ============================================================
-- MER:  Cualitativa (# PK, opcion)  — Especializacion IS-A de Pregunta
-- CORR: "opcion" pasa a ser entidad separada (multivaluado)
--       Cualitativa queda solo con PK=FK
CREATE TABLE cualitativa (
    id_pregunta   INTEGER PRIMARY KEY,         -- PK = FK → Pregunta
    FOREIGN KEY (id_pregunta) REFERENCES pregunta(id_pregunta)
);

-- ============================================================
-- 6. Opcion   (NUEVA - atributo multivaluado de Cualitativa)
-- ============================================================
-- MER:  Opcion era un atributo de Cualitativa, pero al ser
--       multivaluado (una pregunta cualitativa tiene varias
--       opciones de respuesta), se convierte en entidad:
--       Cualitativa(1)──<Opcion(N)
CREATE TABLE opcion (
    id_opcion     INTEGER PRIMARY KEY AUTOINCREMENT,
    id_pregunta   INTEGER NOT NULL,             -- FK → Cualitativa
    opcion        TEXT    NOT NULL,             -- Texto de la opcion de respuesta
    FOREIGN KEY (id_pregunta) REFERENCES cualitativa(id_pregunta)
);

-- ============================================================
-- 7. Cuantitativa
-- ============================================================
-- MER:  Cuantitativa (# PK) — Especializacion IS-A de Pregunta
--       Es la pregunta 1 (unica): calificacion de aspectos
CREATE TABLE cuantitativa (
    id_pregunta   INTEGER PRIMARY KEY,         -- PK = FK → Pregunta
    FOREIGN KEY (id_pregunta) REFERENCES pregunta(id_pregunta)
);

-- ============================================================
-- 8. Categoria
-- ============================================================
-- MER:  Categoria (id PK, nombre)
-- CORR: Cuantitativa-Categoria de N:M → 1:N → FK en Categoria
--       (fue corregido el nombre: era "Cualitativa-categoria")
CREATE TABLE categoria (
    id_categoria  INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre        TEXT    NOT NULL,             -- Nombre de la dimension
    id_pregunta   INTEGER NOT NULL,             -- FK → Cuantitativa
    FOREIGN KEY (id_pregunta) REFERENCES cuantitativa(id_pregunta)
);

-- ============================================================
-- 9. Aspecto
-- ============================================================
-- MER:  Aspecto (id PK, Imp., Satisf.)
-- CORR: Categoria-Aspecto de N:M → 1:N → FK en Aspecto
CREATE TABLE aspecto (
    id_aspecto    INTEGER PRIMARY KEY AUTOINCREMENT,
    importancia   INTEGER CHECK(importancia BETWEEN 1 AND 5),
                  -- Calificacion de importancia (escala 1-5)
    satisfaccion  INTEGER CHECK(satisfaccion BETWEEN 1 AND 5),
                  -- Calificacion de satisfaccion (escala 1-5)
    id_categoria  INTEGER NOT NULL,             -- FK → Categoria
    FOREIGN KEY (id_categoria) REFERENCES categoria(id_categoria)
);

-- ============================================================
-- INDICES
-- ============================================================
CREATE INDEX idx_encuesta_cliente   ON encuesta(cod_revop);
CREATE INDEX idx_encuesta_servicio  ON encuesta(id_servicio);
CREATE INDEX idx_pregunta_encuesta  ON pregunta(id_encuesta);
CREATE INDEX idx_opcion_pregunta    ON opcion(id_pregunta);
CREATE INDEX idx_categoria_pregunta ON categoria(id_pregunta);
CREATE INDEX idx_aspecto_categoria  ON aspecto(id_categoria);

-- ============================================================
-- DATOS INICIALES
-- ============================================================

-- Servicios
INSERT INTO servicio (nombre) VALUES
    ('Desarrollo de aplicaciones'),
    ('Despliegue de sistemas'),
    ('Seguridad informatica'),
    ('Soporte tecnico');

-- Cliente de ejemplo
INSERT INTO cliente (cod_revop, nombre) VALUES
    ('REV-001', 'Empresa de Telecomunicaciones de Cuba S.A.');

-- Encuesta de ejemplo
INSERT INTO encuesta (descrip, fecha, cod_revop, id_servicio)
VALUES ('Encuesta de satisfaccion Q1 2026', '2026-05-15', 'REV-001', 1);

-- Pregunta 1: Cuantitativa (calificacion de aspectos)
INSERT INTO pregunta (descripc, id_encuesta, tipo)
VALUES ('Califique del 1 al 5 la importancia y satisfaccion de cada aspecto', 1, 'cuantitativa');

-- Preguntas 2-7: Cualitativas
INSERT INTO pregunta (descripc, id_encuesta, tipo) VALUES
    ('Motivo de eleccion de la entidad',                     1, 'cualitativa'),
    ('Nivel general de satisfaccion',                        1, 'cualitativa'),
    ('Comparacion con expectativas',                         1, 'cualitativa'),
    ('Intencion de recompra',                                1, 'cualitativa'),
    ('Recomendacion a otras entidades',                      1, 'cualitativa'),
    ('Sugerencias de mejora y propuestas de nuevos servicios', 1, 'cualitativa');

-- Cuantitativa (pregunta 1)
INSERT INTO cuantitativa (id_pregunta) VALUES (1);

-- Categorias de la pregunta cuantitativa
INSERT INTO categoria (nombre, id_pregunta) VALUES
    ('Relacion con el Cliente', 1),
    ('Cumplimiento del Contrato', 1),
    ('Calidad Tecnica del Servicio', 1);

-- Aspectos por categoria
-- Categoria 1: Relacion con el Cliente
INSERT INTO aspecto (importancia, satisfaccion, id_categoria) VALUES
    (5, 4, 1),   -- Profesionalidad
    (4, 4, 1),   -- Atencion personalizada
    (5, 3, 1),   -- Viabilidad de solicitud
    (4, 4, 1);   -- Prontitud

-- Categoria 2: Cumplimiento del Contrato
INSERT INTO aspecto (importancia, satisfaccion, id_categoria) VALUES
    (5, 5, 2),   -- Tiempo de respuesta
    (5, 4, 2),   -- Cumplimiento de exigencias
    (4, 4, 2),   -- Cumplimiento de cronograma
    (3, 4, 2);   -- Posibilidad de nueva solicitud

-- Categoria 3: Calidad Tecnica del Servicio
INSERT INTO aspecto (importancia, satisfaccion, id_categoria) VALUES
    (5, 5, 3),   -- Fiabilidad de informacion
    (4, 4, 3),   -- Experiencia en equipo
    (5, 4, 3),   -- Calidad y responsabilidad
    (4, 3, 3);   -- Aplicacion de normas y procedimientos

-- Cualitativas (preguntas 2-7)
INSERT INTO cualitativa (id_pregunta) VALUES
    (2), (3), (4), (5), (6), (7);

-- Opciones para cada pregunta cualitativa
-- Pregunta 2: Motivo de eleccion
INSERT INTO opcion (id_pregunta, opcion) VALUES
    (2, 'Mejor servicio'),
    (2, 'Menor precio'),
    (2, 'Mayor profesionalidad'),
    (2, 'Unico centro'),
    (2, 'Otros');

-- Pregunta 3: Nivel general de satisfaccion
INSERT INTO opcion (id_pregunta, opcion) VALUES
    (3, 'Muy satisfecho'),
    (3, 'Satisfecho'),
    (3, 'Indiferente'),
    (3, 'Insatisfecho'),
    (3, 'Poco satisfecho');

-- Pregunta 4: Comparacion con expectativas
INSERT INTO opcion (id_pregunta, opcion) VALUES
    (4, 'Mucho mejor'),
    (4, 'Algo mejor'),
    (4, 'Tal como esperaba'),
    (4, 'Algo peor'),
    (4, 'Mucho peor');

-- Pregunta 5: Intencion de recompra
INSERT INTO opcion (id_pregunta, opcion) VALUES
    (5, 'Seguro que si'),
    (5, 'No sabe'),
    (5, 'Seguro que no');

-- Pregunta 6: Recomendacion
INSERT INTO opcion (id_pregunta, opcion) VALUES
    (6, 'Seguro que si'),
    (6, 'No sabe'),
    (6, 'Seguro que no');

-- Pregunta 7: Sugerencias (sin opciones predefinidas - campo abierto)

-- ============================================================
-- FIN DEL SCRIPT
-- ============================================================
