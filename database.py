import asyncpg
import os
from dotenv import load_dotenv
load_dotenv()

conn = None

async def connect():
    global conn
    try:
        conn = await asyncpg.create_pool(
            database =os.getenv('DB_NAME'),
            user = os.getenv('DB_USER'),
            password =os.getenv('DB_PASSWORD'),
            host =os.getenv('DB_HOST'),
            port =os.getenv('DB_PORT'),
        )
        print("Connected db")
    except Exception as e:
        print("ERROR: ",e)

async def create_tables():
    try:
        await conn.execute("""Create table if not exists vacancy(
        id serial primary key,
        title varchar(255) not null,
        company varchar(255) not null,
        salary int check(salary>0)
        );
        create table if not exists application(
        id serial primary key,
        tg_id bigint not null,
        vacancy_id int references vacancy(id),
        full_name varchar(255) not null,
        phone varchar(100) not null
        )
""")
        print("Created tables")
    except Exception as e:
        print("ERROR: ",e)

async def add_vacancies(title,company,salary):
    try:
        res = await conn.execute("Insert into vacancy(title,company,salary) values($1,$2,$3)", title,company,salary)
        return res
    except Exception as e:
        print("ERROR: ",e)
        return False

async def show_all_vacancii():
    try:
        res = await conn.fetch("Select * from vacancy")
        return res
    except Exception as e:
        print("Ягон вакансии надори мутаассифона")
        return False

async def get_vacanci(vacancy_id):
    try:
        res = await conn.fetchrow("Select * from vacancy where id = $1", vacancy_id)
        return res
    except Exception as e:
        print("ERROR :",e)
        return False

async def add_aplication(tg_id, vacancy_id, full_name, phone):
    try:
        res = await conn.execute("Insert into application(tg_id, vacancy_id, full_name, phone) values($1,$2,$3,$4)", tg_id, vacancy_id, full_name, phone)
        return res
    except Exception as e:
        print("ERROR :",e)
        return False

async def get_my_appl(tg_id):
    try:
        res = await conn.fetch("""
    select a.id, v.title, v.company, v.salary, a.full_name, a.phone from application as a
    join vacancy as v on v.id = a.vacancy_id
    where a.tg_id = $1
""",tg_id)
        return res
    except Exception as e:
        print("ERROR: ",e)
        return []

async def delete_appl(app_id):
    try:
        res = await conn.execute("Delete from application where id = $1",app_id)
        return res
    except Exception as e:
        print("ERROR: ",e)
        return False

async def get_vacancy(vacancy_id):
    try:
        return await conn.fetch("SELECT full_name, phone FROM application WHERE vacancy_id = $1", vacancy_id)
    except Exception as e:
        print("ERROR:", e)
        return []
