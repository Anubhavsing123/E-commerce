from fastapi import FastAPI
from account.User.router import router as r1
from account.Product.router.category import router as r2
from account.Product.router.product import router as r3
from account.Cart.router import router as r4
from account.Address.router import router as r5
from account.order.router import router as r6
from account.payment.router import router as r7
from fastapi.middleware.cors import CORSMiddleware
from decouple import config
from fastapi.staticfiles import StaticFiles
app=FastAPI(title="Hello",tags=["ECommerce"])
app.mount("/upload",StaticFiles(directory="upload"),name="upload")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[config("FROENTED_URL")],
    allow_methods=["*"],
    allow_credentials=True,
    allow_headers=["*"]

)
app.include_router(r1,prefix="/api/user/router",tags=["account_user"])
app.include_router(r2)
app.include_router(r3)
app.include_router(r4)
app.include_router(r5,prefix="/api/address/router",tags=["Address"])
app.include_router(r6,prefix="/api/order/router",tags=["Order"])
app.include_router(r7,prefix="/api/order/payment",tags=["payment"])
@app.get("/")
async def get_he():
    return "hello"