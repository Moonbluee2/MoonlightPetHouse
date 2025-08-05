# 🌙 MoonlightPetHouse

Sistema web para la gestión de una guardería de mascotas diurna y nocturna.

---

## 🚀 ¿Qué hace este proyecto?

Permite:
- Registrar mascotas
- Ver mascotas registradas por mes
- Visualizar reportes e ingresos
- Registrar usuarios y editar perfil

---

## 🧾 Requisitos

- Python 3.10+
- MySQL
- pip
- Git

---

## 🔧 Instalación y configuración

### 1. Clonar el repositorio

```bash
git clone https://github.com/TU_USUARIO/MoonlightPetHouse.git
cd MoonlightPetHouse
```

### 2. Crear entorno virtual e instalar dependencias

```bash
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configurar la base de datos MySQL

1. Ingresa a MySQL y crea la base de datos:

```sql
CREATE DATABASE moonlight_pet CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

2. Edita `settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'moonlight_pet',
        'USER': 'tu_usuario_mysql',
        'PASSWORD': 'tu_contraseña_mysql',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

---

## 💽 Restaurar o exportar la base de datos

### Para restaurar:

```bash
mysql -u root -p moonlight_pet < db.sql
```

### Para exportar:

```bash
mysqldump -u root -p moonlight_pet > db.sql
```

---

## ⚙️ Migraciones y superusuario

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

---

## ▶️ Ejecutar el servidor

```bash
python manage.py runserver
```

Luego abre [http://localhost:8000](http://localhost:8000) en tu navegador.

---

## 📅 Última actualización

05/08/2025
