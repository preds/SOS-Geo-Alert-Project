python manage.py runserver

python manage.py runserver 192.168.11.124:8000


    tree -I 'venv' -a


Get-ChildItem -Recurse -Directory | Where-Object { $_.Name -ne '.venv' }


<!-- #Creer des applications  -->

python manage.py startapp users
python manage.py startapp devices
python manage.py startapp carriers
python manage.py startapp monitoring
python manage.py startapp alerts
python manage.py startapp geofencing
python manage.py startapp analytics
python manage.py startapp clients
python manage.py startapp weares
python manage.py startapp incidents

<!-- creer les utilisateurs et les groupes par defaults -->

python manage.py createusersgroups




utilisateur pgadmin : $ cat ~/pg_stack/docker-compose.yml
version: '3.8'

services:
  db:
    image: postgres:15
    container_name: geo_postgres
    restart: always
    environment:
      POSTGRES_USER: investigapole
      POSTGRES_PASSWORD: investigapole
      POSTGRES_DB: geo_alert_db
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data

  pgadmin:
    image: dpage/pgadmin4
    container_name: geo_pgadmin
    restart: always
    environment:
      PGADMIN_DEFAULT_EMAIL: admin@geoalert.org
      PGADMIN_DEFAULT_PASSWORD: root2020
    ports:
      - "5050:80"
    depends_on:
      - db

volumes:
  pgdata:



admin site on a orion/root2020 et investigapole/investigapole



fichier modification postgre docker 
sudo nano /var/lib/docker/volumes/geo_postgres_data/_data/postgresql.conf
sudo nano /var/lib/docker/volumes/geo_postgres_data/_data/pg_hba.conf


supprimer les migrations d'une app 
geo_alert_db=# DELETE FROM django_migrations WHERE app='clients';