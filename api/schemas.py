from pydantic import BaseModel, Field
from typing import Optional, List


class TaxiInvoiceResponse(BaseModel):
    """出租车发票识别结果模型（英文key）"""
    sequence: int = Field(1, description="发票顺序")
    InvoiceCode: Optional[str] = Field(None, description="发票代码")
    InvoiceNum: Optional[str] = Field(None, description="发票号码")
    TaxiNum: Optional[str] = Field(None, description="车牌号")
    Date: Optional[str] = Field(None, description="开票日期")
    PickupTime: Optional[str] = Field(None, description="上车时间")
    DropoffTime: Optional[str] = Field(None, description="下车时间")
    Fare: Optional[str] = Field(None, description="金额（与总金额一致）")
    FuelOilSurcharge: Optional[str] = Field(None, description="燃油附加费")
    CallServiceSurcharge: Optional[str] = Field(None, description="叫车服务费")
    TotalFare: Optional[str] = Field(None, description="总金额")
    Location: Optional[str] = Field(None, description="开票城市")
    Province: Optional[str] = Field(None, description="省")
    City: Optional[str] = Field(None, description="市")
    PricePerkm: Optional[str] = Field(None, description="单价")
    Distance: Optional[str] = Field(None, description="里程数")


class APIResponse(BaseModel):
    """统一成功响应"""
    code: int = Field(200, description="响应码")
    message: str = Field("success", description="响应信息")
    data: Optional[List[TaxiInvoiceResponse]] = Field(None, description="识别结果列表")


class APIErrorResponse(BaseModel):
    """统一错误响应"""
    code: int = Field(..., description="错误码")
    message: str = Field(..., description="错误信息")
    detail: Optional[str] = Field(None, description="错误详情")
