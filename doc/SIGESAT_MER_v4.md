# SIGESAT - Modelo Entidad-Relación (v4)

## Diagrama MER

```mermaid
erDiagram
    %% 1. ENTIDADES DE NEGOCIO
    CLIENTE ||--o{ ENCUESTA : "recibe"
    SERVICIO ||--o{ ENCUESTA : "ofrece"
    
    %% 2. LA ENCUESTA Y SUS PREGUNTAS (Relación directa)
    ENCUESTA ||--o{ PREGUNTA : "contiene"
    
    %% 3. JERARQUÍA DE PREGUNTAS (IS-A)
    PREGUNTA ||--|| CUALITATIVA : "es"
    PREGUNTA ||--|| CUANTITATIVA : "es"
    
    %% 4. ESTRUCTURA DE CADA TIPO
    %% Cuantitativa se divide en Categorias y Aspectos
    CUANTITATIVA ||--o{ CATEGORIA : "agrupa en"
    CATEGORIA ||--o{ ASPECTO : "detalla"
    
    %% Cualitativa tiene opciones posibles (el catálogo)
    CUALITATIVA ||--o{ OPCION : "ofrece como"
    
    %% 5. LAS RESPUESTAS (Lo que llena el usuario)
    %% Aquí se vincula la Encuesta con lo que respondió
    ENCUESTA ||--o{ RESPUESTA_ASPECTO : "recibe calificaciones"
    ASPECTO ||--o{ RESPUESTA_ASPECTO : "es evaluado en"
    
    ENCUESTA ||--o{ RESPUESTA_CUALITATIVA : "recibe selecciones"
    CUALITATIVA ||--o{ RESPUESTA_CUALITATIVA : "es respondida en"
    OPCION ||--o{ RESPUESTA_CUALITATIVA : "se elige como"

    CLIENTE {
        string cod_revop PK
        string nombre
        string tipo
        string institucion
        string telefono
        string correo
        string direccion
    }
    SERVICIO {
        int id_servicio PK
        string nombre
        string descripcion
    }
    ENCUESTA {
        int id_encuesta PK
        date fecha
        string estado
        string cod_revop FK
        int id_servicio FK
    }
    PREGUNTA {
        int id_pregunta PK
        string texto
        string tipo
        int id_encuesta FK
    }
    CUALITATIVA {
        int id_pregunta PK
    }
    CUANTITATIVA {
        int id_pregunta PK
    }
    OPCION {
        int id_opcion PK
        string texto_opcion
        int id_pregunta FK
    }
    CATEGORIA {
        int id_categoria PK
        string nombre
        int id_pregunta FK
    }
    ASPECTO {
        int id_aspecto PK
        string nombre
        int id_categoria FK
    }
    RESPUESTA_ASPECTO {
        int id_respuesta PK
        int id_encuesta FK
        int id_aspecto FK
        int importancia
        int satisfaccion
    }
    RESPUESTA_CUALITATIVA {
        int id_respuesta PK
        int id_encuesta FK
        int id_pregunta FK
        int id_opcion FK
    }
```

## Descripción de Entidades
*   **Cliente / Servicio**: Entidades de negocio base.
*   **Encuesta**: Vincula un cliente y un servicio en una fecha.
*   **Pregunta**: Superclase que define el texto y tipo. Se especializa en `Cualitativa` y `Cuantitativa`.
*   **Opcion**: Catálogo de respuestas posibles para preguntas cualitativas.
*   **Categoria / Aspecto**: Estructura jerárquica para preguntas cuantitativas.
*   **Respuesta_Aspecto / Respuesta_Cualitativa**: Tablas que guardan las respuestas reales del usuario, separando la definición de la instancia.
