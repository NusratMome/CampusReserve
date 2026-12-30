\getenv app_password APP_DB_PASSWORD

CREATE ROLE campusreserve_user
    WITH LOGIN PASSWORD :'app_password';

CREATE DATABASE campusreserve
    OWNER campusreserve_user;