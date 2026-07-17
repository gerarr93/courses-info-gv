# Evidencias de funcionamiento

Proyecto: course-info-python (FastAPI + SQLite + JWT)
Generado automaticamente a partir de la ejecucion real del proyecto.

## 1. Suite de pruebas (pytest)

```
..............................                                           [100%]
30 passed, 1 warning in 13.49s
```

## 2. Flujo end-to-end contra el servidor real (uvicorn + curl)

```
$ curl -X POST http://127.0.0.1:8124/auth/login -d 'username=admin&password=admin123'
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsImV4cCI6MTc4NDI1NTgyM30.WBR3hpa7tLoVnojNRBX0ryIezGZ4avZu5F3ISVtoeR0","token_type":"bearer"}

# POST /grades SIN token:
$ curl -X POST http://127.0.0.1:8124/grades/ -d '{...}'   ->  HTTP 401

# POST /grades CON token:
$ curl -X POST http://127.0.0.1:8124/grades/ -H 'Authorization: Bearer <token>' -d '{...}'
{"id":1,"authorId":1,"courseId":"fastapi-101","grade":9}

# GET /grades:
[{"id":1,"authorId":1,"courseId":"fastapi-101","grade":9}]

# PUT /grades/1 (nota -> 10):  HTTP 204
# GET /grades/1:
{"id":1,"authorId":1,"courseId":"fastapi-101","grade":10}

# DELETE /grades/1:  HTTP 204
# GET /grades/1 tras borrar:  HTTP 404
```
