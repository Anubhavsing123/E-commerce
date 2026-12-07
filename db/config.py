from decouple import config
Host=config("HOST")
#cast int covert incoming varibale from string to int
port=config("PORT",cast=int)
username=config("DB_USERNAME")
password=config("PASSWORD")
db_name=config("DATABASE")
ca_path=config("CA")