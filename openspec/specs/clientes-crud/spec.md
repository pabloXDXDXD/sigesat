# Clientes CRUD Specification

## Purpose

Gestión del catálogo de clientes del sistema. Permite al personal de Mercadotecnia registrar, consultar, modificar y eliminar clientes, con validación de integridad referencial antes de eliminar.

## Requirements

### REQ-1: Listar Clientes con Filtros

The system MUST list active clientes with pagination and filter by nombre, tipo, institucion and fecha de registro.

#### Scenario: Listado completo

- GIVEN existen clientes registrados
- WHEN el usuario accede a /clientes
- THEN el sistema muestra una tabla paginada con todos los clientes

#### Scenario: Filtrar por nombre

- GIVEN existen clientes con distintos nombres
- WHEN el usuario ingresa un término de búsqueda en el campo nombre
- THEN el sistema filtra mostrando solo coincidencias parciales

#### Scenario: Filtros combinados

- GIVEN existen clientes de varios tipos e instituciones
- WHEN el usuario selecciona tipo E institución en los filtros
- THEN el sistema aplica ambos filtros concurrentemente

### REQ-2: Registrar Nuevo Cliente

The system MUST create a cliente with codigo_revop, nombre, tipo, institucion, telefono, correo, direccion. Fields codigo_revop and nombre are REQUIRED. codigo_revop MUST be unique.

#### Scenario: Registro exitoso

- GIVEN el formulario tiene todos los campos requeridos válidos
- WHEN el usuario envía POST a /clientes/nuevo
- THEN el sistema crea el cliente y redirige al listado con flash success

#### Scenario: Código duplicado

- GIVEN ya existe un cliente con ese codigo_revop
- WHEN el usuario intenta registrar otro con el mismo código
- THEN el sistema rechaza con error de validación "código ya existe"

#### Scenario: Campos requeridos ausentes

- GIVEN faltan codigo_revop o nombre en el formulario
- WHEN el usuario intenta enviar
- THEN el sistema muestra errores de validación en los campos faltantes

### REQ-3: Modificar Cliente

The system MUST update cliente fields. Uniqueness validation of codigo_revop MUST exclude the own record.

#### Scenario: Edición exitosa

- GIVEN existe un cliente registrado
- WHEN el usuario modifica sus datos en /clientes/<id>/editar
- THEN el sistema persiste los cambios y redirige con flash success

#### Scenario: Mismo código en edición

- GIVEN el cliente mantiene su propio codigo_revop sin cambios
- WHEN el usuario edita otros campos
- THEN el sistema permite la actualización sin error de unicidad

#### Scenario: Código duplicado en edición

- GIVEN otro cliente ya usa el codigo_revop deseado
- WHEN el usuario intenta cambiar a ese código
- THEN el sistema rechaza con error de validación

### REQ-4: Eliminar Cliente

The system MUST delete a cliente ONLY if it has zero associated encuestas. Otherwise MUST block deletion.

#### Scenario: Eliminación permitida

- GIVEN el cliente no tiene encuestas asociadas
- WHEN el usuario envía POST a /clientes/<id>/eliminar
- THEN el sistema elimina el registro y redirige con flash success

#### Scenario: Eliminación bloqueada por integridad referencial

- GIVEN el cliente tiene una o más encuestas asociadas
- WHEN el usuario intenta eliminar
- THEN el sistema NO elimina y muestra flash error "tiene encuestas asociadas"
