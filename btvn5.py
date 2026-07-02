from fastapi import FastAPI,HTTPException,status,Request
from fastapi.responses import JSONResponse
from datetime import datetime
from fastapi.exceptions import RequestValidationError

app = FastAPI()
orders_db = [
    {"id": 1, "code": "SP001", "status": "PENDING"},
    {"id": 2, "code": "SP002", "status": "DELIVERED"}
]
def build_envelope(status_code:int,messgae:str,data,path:str):
    return{
        'statusCode':status_code,
        'message':messgae,
        'data':data,
        'path':path,
        "error": status_code >= 400,
        "timestamp": datetime.now().isoformat()
    }
    
@app.delete("/orders/{order_id}")
def delete_order(order_id:int):
    found=next((o for o in orders_db if o['id']==order_id),None)
    if not found:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not found")
    if found['status']=='DELIVERED':
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="DELIVERED")
    if found['status']=='PENDING':
        found['status']='CANCELLED'
    return {'message':"Success delete order"}
@app.exception_handler(HTTPException)
def handle_http_exception(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=build_envelope(exc.status_code, exc.detail, None, str(request.url.path))
    )
@app.exception_handler(RequestValidationError)
def handle_exception(request:Request,exc:RequestValidationError):
    return JSONResponse(
        status_code=exc.status_code,
        content=build_envelope(422, "Dữ liệu đầu vào không hợp lệ", None, str(request.url.path))
    )
    
@app.exception_handler(HTTPException)
def handle_exception(request:Request,exc:HTTPException):
    return JSONResponse(status_code=exc.status_code,
         content=build_envelope(exc.status_code,exc.detail,None,str(request.url.path)))
