# course-info-python

API REST construida con **FastAPI** que porta la API `course-info-spring` usando
únicamente el módulo `sqlite3` de la librería estándar de Python (sin ORM).

El proyecto base implementaba **Courses** y **Authors**. Esta entrega agrega:

- El endpoint **Grades** (CRUD completo) siguiendo el mismo patrón de diseño de
  Courses y Authors (modelo Pydantic -> repositorio con SQL parametrizado -> router).
- **Autenticación y autorización con JWT** (registro, login y protección de
  endpoints), integrada con todos los módulos de escritura.
- Documentación OpenAPI/Swagger actualizada (generada automáticamente por FastAPI).

## Requisitos

- Python 3.11 o superior.

## Instalación y ejecución

```bash
python -m venv .venv
# Linux / macOS
source .venv/bin/activate
# Windows (PowerShell)
# .venv\Scripts\Activate.ps1

pip install -r requirements.txt
uvicorn app.main:app --reload
```

Al iniciar por primera vez se crea el archivo `./courses.db`, se inicializan las
tablas y se siembra un usuario administrador por defecto para poder probar de
inmediato:

- **usuario:** `admin`
- **contraseña:** `admin123`

Se puede cambiar la ruta de la base de datos y las credenciales por defecto con
variables de entorno:

```bash
COURSE_INFO_DATABASE=/ruta/a/courses.db \
COURSE_INFO_ADMIN_USERNAME=admin \
COURSE_INFO_ADMIN_PASSWORD=admin123 \
COURSE_INFO_SECRET_KEY="una-clave-secreta-larga-y-aleatoria" \
uvicorn app.main:app --reload
```

### Documentacion interactiva

Con el servidor levantado:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc
- **OpenAPI (JSON):** http://127.0.0.1:8000/openapi.json
- **OpenAPI (YAML):** http://127.0.0.1:8000/openapi.yml

En la carpeta `docs/` tambien se incluye una copia generada de `openapi.yml` y
`openapi.json`.

## Autenticacion con JWT

El flujo es el estandar OAuth2 *password* de FastAPI:

1. Registrar un usuario (opcional, ya existe `admin`) con `POST /auth/register`.
2. Obtener un token con `POST /auth/login` (envia `username` y `password` como
   `application/x-www-form-urlencoded`).
3. Enviar el token en la cabecera `Authorization: Bearer <token>` en cada peticion
   protegida.

### Desde Swagger UI

1. Abrir http://127.0.0.1:8000/docs.
2. Pulsar el boton **Authorize** (arriba a la derecha).
3. Ingresar usuario y contrasena (`admin` / `admin123`) y confirmar. A partir de
   ahi Swagger UI adjunta el token automaticamente a las peticiones protegidas.

### Desde `curl`

```bash
# 1. Obtener el token
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/auth/login \
  -d "username=admin&password=admin123" | \
  python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

# 2. Crear una calificacion (endpoint protegido)
curl -X POST http://127.0.0.1:8000/grades/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"authorId":1,"courseId":"fastapi-101","grade":9}'
```

## Endpoints

### auth
| Metodo | Ruta             | Descripcion                                | Protegido |
|--------|------------------|--------------------------------------------|-----------|
| POST   | `/auth/register` | Registra un usuario nuevo                  | No        |
| POST   | `/auth/login`    | Devuelve un token JWT (OAuth2 password)    | No        |
| GET    | `/auth/me`       | Devuelve el usuario autenticado            | Si        |

### courses
| Metodo | Ruta                     | Descripcion                        | Protegido |
|--------|--------------------------|------------------------------------|-----------|
| GET    | `/courses`               | Lista los cursos (ordenados por id)| No        |
| GET    | `/courses/{course_id}`   | Obtiene un curso (404 si no existe)| No        |
| POST   | `/courses/`              | Crea o actualiza (upsert) un curso | Si        |
| PUT    | `/courses/{course_id}`   | Actualiza usando el id de la ruta  | Si        |
| DELETE | `/courses/{course_id}`   | Elimina un curso                   | Si        |
| POST   | `/courses/{course_id}/notes` | Actualiza solo `notes` (text/plain) | Si   |

### authors
| Metodo | Ruta                | Descripcion                          | Protegido |
|--------|---------------------|--------------------------------------|-----------|
| GET    | `/authors`          | Lista los autores (ordenados por id) | No        |
| GET    | `/authors/{handle}` | Obtiene un autor por su `handle`     | No        |

### grades *(implementado en esta entrega)*
| Metodo | Ruta                 | Descripcion                            | Protegido |
|--------|----------------------|----------------------------------------|-----------|
| GET    | `/grades`            | Lista las calificaciones (por id)      | No        |
| GET    | `/grades/{grade_id}` | Obtiene una calificacion (404 si no)   | No        |
| POST   | `/grades/`           | Crea una calificacion (devuelve el id) | Si        |
| PUT    | `/grades/{grade_id}` | Actualiza usando el id de la ruta      | Si        |
| DELETE | `/grades/{grade_id}` | Elimina una calificacion               | Si        |

Criterio de diseno: las **lecturas** (`GET`) son publicas y las **escrituras**
(`POST`, `PUT`, `DELETE`) requieren un JWT valido, en los tres modulos.

## Modelo de datos (`Grade`)

```json
{
  "id": 1,
  "authorId": 1,
  "courseId": "fastapi-101",
  "grade": 9
}
```

Se conservan los nombres de campo en camelCase (`authorId`, `courseId`) por
compatibilidad con la API Java original. En la tabla `grades` se guardan como
`author_id` y `course_id`.

## Estructura del proyecto

```text
course-info-python/
├── app/
│   ├── __init__.py
│   ├── database.py         # Conexion sqlite3 e inicializacion de esquema
│   ├── main.py             # App FastAPI, routers, lifespan y seed de admin
│   ├── models.py           # Modelos Pydantic (dominio + auth)
│   ├── repositories.py     # Repositorios con SQL parametrizado
│   ├── security.py         # Hash de contrasenas (bcrypt) y JWT (python-jose)
│   └── routers/
│       ├── __init__.py
│       ├── auth.py         # /auth/register, /auth/login, /auth/me
│       ├── authors.py      # /authors
│       ├── courses.py      # /courses
│       └── grades.py       # /grades  (nuevo)
├── docs/
│   ├── openapi.yml         # Especificacion OpenAPI generada
│   └── openapi.json
├── tests/
│   ├── conftest.py
│   ├── test_auth.py        # Tests de login/registro/proteccion (nuevo)
│   ├── test_authors.py
│   ├── test_courses.py
│   ├── test_database.py
│   └── test_grades.py      # Tests del CRUD de Grades (nuevo)
├── db_init.sql             # Esquema SQLite (courses, authors, grades, users)
├── smoke_test.py           # Prueba end-to-end reproducible
├── requirements.txt
├── pyproject.toml
└── README.md
```

## Pruebas

Tests unitarios y de integracion con `pytest` (base SQLite temporal por test):

```bash
pytest
```

Prueba end-to-end contra un servidor en ejecucion:

```bash
# terminal 1
uvicorn app.main:app --reload
# terminal 2
python smoke_test.py
```

## Notas de seguridad

- Las contrasenas se almacenan con **bcrypt** (nunca en texto plano).
- Los tokens JWT se firman con `HS256` y expiran a los 60 minutos (configurable
  con `COURSE_INFO_ACCESS_TOKEN_EXPIRE_MINUTES`).
- La clave de firma se toma de `COURSE_INFO_SECRET_KEY`. **Definir una clave
  propia y secreta en produccion**; el valor por defecto es solo para desarrollo.
