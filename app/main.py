# from fastapi import FastAPI
# from app.routes import router
# from dotenv import load_dotenv

# load_dotenv()

# app = FastAPI()

# app.include_router(router)


# from fastapi import FastAPI
# from fastapi.staticfiles import StaticFiles
# from fastapi.responses import FileResponse
# from app.routes import router
# from dotenv import load_dotenv

# load_dotenv()

# app = FastAPI()
# app.include_router(router)

# @app.get("/")
# def root():
#     return FileResponse("static/index.html")

# app.mount("/static", StaticFiles(directory="static"), name="static")



from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from app.routes import router
from app.db_init import init_db
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def root():
    return FileResponse("static/login.html")

@app.get("/chat")
def chat():
    return FileResponse("static/index.html")

app.mount("/static", StaticFiles(directory="static"), name="static")
