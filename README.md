# Library API

[Español](#español) · [English](#english)

---

## Español

API REST para gestionar los libros de una biblioteca, desarrollada con FastAPI. Los libros se guardan mediante SQLAlchemy en la base de datos indicada por la variable de entorno `DB_URL`. Si no se indica ninguna, se usa una base de datos SQLite (`library.db`). Las tablas se crean automáticamente al arrancar la API. La documentación interactiva se encuentra en `/docs`: `http://localhost:8000/docs` en local o `http://localhost:8080/docs` con Docker Compose.

### Puesta en marcha[^1]

La API puede arrancarse de dos formas.

#### En local

Durante el desarrollo, use SQLite. Requiere [uv](https://docs.astral.sh/uv/) y [Python](https://www.python.org/downloads/) 3.13 o superior. Una vez instalados, desde esta carpeta:

```powershell
uv sync                                   # Instala las dependencias.
uv run uvicorn api.main:app --reload      # Arranca la API en http://localhost:8000.
```

#### Con Docker Compose

La aplicación completa, con MariaDB y datos persistentes. Solo requiere [Docker](https://docs.docker.com/get-started/get-docker/) (en Windows, Docker Desktop).

Se levantan dos contenedores en la red `library-net`:

- **`library-api`:** la API, publicada en el puerto `8080` del huésped.
- **`library-db`:** MariaDB, con los datos en el volumen `library-db-data`. No se publica en el huésped.

La API se conecta a la base de datos por el nombre de su contenedor y no arranca hasta que MariaDB está lista.

Antes del primer arranque, hay que crear el archivo `.env` con las credenciales a partir de la plantilla y cambiar las contraseñas. MariaDB solo las aplica la primera vez, con el volumen vacío. La contraseña de `MARIADB_PASSWORD` forma parte de la cadenea de conexión, por lo que no puede contener caracteres significativos en una URL (`@ : / ? # [ ] %`) sin ser codificados.

Desde esta carpeta:

```powershell
Copy-Item .env.example .env               # Crea .env; después, edita las contraseñas.
docker compose up -d --build              # Construye la imagen de la API y arranca ambos contenedores.
docker compose logs api                   # Muestra el log de la API (-f para seguirlo).
docker compose down                       # Detiene y elimina los contenedores y la red. Los datos se conservan.
```

Unos segundos después de `up`, la API responde en `http://localhost:8080`.

> **Atención:** `docker compose down -v` elimina también el volumen y, con él, todos los libros.

### *Endpoints*

| Método | Ruta | Descripción | Éxito | Errores |
|---|---|---|---|---|
| `GET` | `/books` | Lista todos los libros. | `200` | — |
| `GET` | `/books/{book_id}` | Obtiene un libro por su ID. | `200` | `404`, `422` |
| `POST` | `/books` | Crea un libro. | `201` | `422` |
| `DELETE` | `/books/{book_id}` | Elimina un libro. La respuesta no tiene cuerpo. | `204` | `404`, `422` |

#### Cuerpo de `POST /books`

```json
{
  "title": "Cien años de soledad",
  "description": "Historia de la familia Buendía.",
  "author": "Gabriel García Márquez",
  "published_year": 1967,
  "available_units": 3
}
```

- `title` y `author` (hasta 255 caracteres) son obligatorios y no pueden quedar vacíos.
- `description` y `published_year` son opcionales.
- `available_units` no puede ser negativo; si no se indica, vale `1`.
- Los espacios al principio y al final se eliminan.

### Errores

Todas las respuestas de error tienen un campo `detail` que explica el problema.

- **`404`:** no existe ningún libro con el ID indicado.
- **`422`:** datos de entrada no válidos (falta un campo, un título en blanco, un número en un campo de texto, un ID que no es un número…).

### Funcionalidades adicionales

- **Tareas en segundo plano:** cada consulta, creación o eliminación de libros se registra en el *log* después de enviar la respuesta (`BackgroundTasks`).
- **Trazabilidad de errores:** las respuestas `404` y `422` también se registran en el *log*, con el método, la ruta y el motivo.
- **Control de errores:** excepciones de dominio propias, transformadas en respuestas HTTP por manejadores registrados en la aplicación.

### Estructura

| Archivo | Contenido |
|---|---|
| [api/main.py](api/main.py) | Aplicación FastAPI: arranque y manejadores de errores. |
| [api/routers/books.py](api/routers/books.py) | *Endpoints* de `/books` y sus dependencias. |
| [api/services.py](api/services.py) | `BookManager`: la lógica de negocio. |
| [api/repositories.py](api/repositories.py) | `BookRepository` (abstracta) y su implementación con SQLAlchemy. |
| [api/models.py](api/models.py) | Modelo de la tabla `book`. |
| [api/schemas.py](api/schemas.py) | Modelos Pydantic de entrada y salida. |
| [api/exceptions.py](api/exceptions.py) | Excepciones de dominio. |
| [api/config.py](api/config.py) | Configuración leída de variables de entorno (`DB_URL`). |
| [api/database.py](api/database.py) | Conexión a la base de datos y sesiones. |
| [Dockerfile](Dockerfile) | Imagen de la API. |
| [.dockerignore](.dockerignore) | Archivos que no se envían al construir la imagen. |
| [docker-compose.yml](docker-compose.yml) | Contenedores de la API y de MariaDB, su red y el volumen de datos. |
| [.env.example](.env.example) | Plantilla de las credenciales de `.env`. |

---

## English

A REST API for managing a library's books, built with FastAPI. Books are stored through SQLAlchemy in the database named by the `DB_URL` environment variable. If none is given, a SQLite database (`library.db`) is used. The tables are created automatically when the API starts. The interactive documentation is at `/docs`: `http://localhost:8000/docs` locally, or `http://localhost:8080/docs` with Docker Compose.

### Getting started[^1]

There are two ways to start the API.

#### Locally

For development. It uses SQLite. Requires [uv](https://docs.astral.sh/uv/) and [Python](https://www.python.org/downloads/) 3.13 or later. Once both are installed, from this folder:

```powershell
uv sync                                   # Installs the dependencies.
uv run uvicorn api.main:app --reload      # Starts the API on http://localhost:8000.
```

#### With Docker Compose

The complete application, with MariaDB and persistent data. Requires only [Docker](https://docs.docker.com/get-started/get-docker/) (Docker Desktop on Windows).

It starts two containers on the `library-net` network:

- **`library-api`:** the API, published on host port `8080`.
- **`library-db`:** MariaDB, with its data in the `library-db-data` volume. It isn't published on the host.

The API connects to the database by its container name, and doesn't start until MariaDB is ready.

Before the first start, create the `.env` file with the credentials from the template, and change the passwords. MariaDB applies them only the first time, while the volume is empty. `MARIADB_PASSWORD` is part of the connection string, so it can't contain URL meaningful characters such as `@ : / ? # [ ] %`, unless encoded.

From this folder:

```powershell
Copy-Item .env.example .env               # Creates .env; then edit the passwords.
docker compose up -d --build              # Builds the API image and starts both containers.
docker compose logs api                   # Shows the API's log (-f to follow it).
docker compose down                       # Stops and removes the containers and the network. The data is kept.
```

A few seconds after `up`, the API answers on `http://localhost:8080`.

> **Warning:** `docker compose down -v` also deletes the volume and, with it, every book.

### Endpoints

| Method | Path | Description | Success | Errors |
|---|---|---|---|---|
| `GET` | `/books` | Lists every book. | `200` | — |
| `GET` | `/books/{book_id}` | Gets a book by its ID. | `200` | `404`, `422` |
| `POST` | `/books` | Creates a book. | `201` | `422` |
| `DELETE` | `/books/{book_id}` | Deletes a book. The response has no body. | `204` | `404`, `422` |

#### `POST /books` body

```json
{
  "title": "One Hundred Years of Solitude",
  "description": "The story of the Buendía family.",
  "author": "Gabriel García Márquez",
  "published_year": 1967,
  "available_units": 3
}
```

- `title` and `author` (up to 255 characters) are required and can't be blank.
- `description` and `published_year` are optional.
- `available_units` can't be negative; it defaults to `1`.
- Leading and trailing spaces are removed.

### Errors

Every error response has a `detail` field that explains the problem.

- **`404`:** no book has the given ID.
- **`422`:** invalid input (a missing field, a blank title, a number in a text field, an ID that isn't a number…).

### Additional features

- **Background tasks:** every read, creation or deletion of books is written to the log after the response is sent (`BackgroundTasks`).
- **Error tracing:** `404` and `422` responses are also written to the log, with the method, path and reason.
- **Error control:** custom domain exceptions, turned into HTTP responses by handlers registered on the application.

### Structure

| File | Contents |
|---|---|
| [api/main.py](api/main.py) | FastAPI application: startup and error handlers. |
| [api/routers/books.py](api/routers/books.py) | `/books` endpoints and their dependencies. |
| [api/services.py](api/services.py) | `BookManager`: the business logic. |
| [api/repositories.py](api/repositories.py) | `BookRepository` (abstract) and its SQLAlchemy implementation. |
| [api/models.py](api/models.py) | Model of the `book` table. |
| [api/schemas.py](api/schemas.py) | Pydantic input and output models. |
| [api/exceptions.py](api/exceptions.py) | Domain exceptions. |
| [api/config.py](api/config.py) | Settings read from environment variables (`DB_URL`). |
| [api/database.py](api/database.py) | Database connection and sessions. |
| [Dockerfile](Dockerfile) | API image. |
| [.dockerignore](.dockerignore) | Files left out of the image build. |
| [docker-compose.yml](docker-compose.yml) | The API and MariaDB containers, their network and the data volume. |
| [.env.example](.env.example) | Template for the credentials in `.env`. |


[^1]: [ES] Esta actividad ha sido desarrollada sobre un sistema Windows y los comandos de terminal que aparecen en este documento son propios de PowerShell. [EN] This project was developed on Windows, and the terminal commands in this document are PowerShell commands.
