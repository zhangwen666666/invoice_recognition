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


# 定义单条商品明细的独立模型
class CommodityDetail(BaseModel):
    """单条增值税发票项目明细模型"""
    CommodityName: Optional[str] = Field(None, description="项目名称")
    CommodityType: Optional[str] = Field(None, description="规格型号")
    CommodityUnit: Optional[str] = Field(None, description="单位")
    CommodityPrice: Optional[str] = Field(None, description="单价")
    CommodityNum: Optional[str] = Field(None, description="数量")
    CommodityAmount: Optional[str] = Field(None, description="金额")
    CommodityTaxRate: Optional[str] = Field(None, description="税率")
    CommodityTax: Optional[str] = Field(None, description="商品税额")


class TravelDetail(BaseModel):
    """单条增值税发票出行明细模型"""
    PassengerName: Optional[str] = Field(None, description="出行人")
    PassengerIdNum: Optional[str] = Field(None, description="有效身份证号")
    PassengerDate: Optional[str] = Field(None, description="出行日期")
    PassengerDeparture: Optional[str] = Field(None, description="出发地")
    PassengerArrival: Optional[str] = Field(None, description="到达地")
    PassengerClass: Optional[str] = Field(None, description="等级")
    PassengerVehicleType: Optional[str] = Field(None, description="交通工具类型")


class VATInvoiceResponse(BaseModel):
    """增值税发票识别结果模型"""
    ServiceType: Optional[str] = Field(None, description="发票消费类型")
    InvoiceType: Optional[str] = Field(None, description="发票种类")
    InvoiceNum: Optional[str] = Field(None, description="发票号码")
    InvoiceCode: Optional[str] = Field(None, description="发票代码")
    Date: Optional[str] = Field(None, description="开票日期")
    OnlinePay: Optional[str] = Field(None, description="电子支付标识")
    CompanySeal: Optional[str] = Field(None, description="是否存在公司印章(1存在0不存在)")
    PurchaserName: Optional[str] = Field(None, description="购方名称")
    PurchaserRegisterNum: Optional[str] = Field(None, description="购方纳税人识别号")
    PurchaserAddress: Optional[str] = Field(None, description="购方地址及电话")
    PurchaserBank: Optional[str] = Field(None, description="购方开户行及账号")
    SellerName: Optional[str] = Field(None, description="销售方名称")
    SellerRegisterNum: Optional[str] = Field(None, description="销售方纳税人识别号")
    SellerAddress: Optional[str] = Field(None, description="销售方地址及电话")
    SellerBank: Optional[str] = Field(None, description="销售方开户行及账号")
    TotalAmount: Optional[str] = Field(None, description="合计金额")
    TotalTax: Optional[str] = Field(None, description="合计税额")
    AmountInWords: Optional[str] = Field(None, description="大写价税合计")
    AmountInFiguers: Optional[str] = Field(None, description="小写价税合计")
    NoteDrawer: Optional[str] = Field(None, description="开票人")
    Payee: Optional[str] = Field(None, description="收款人")
    Checker: Optional[str] = Field(None, description="复核")
    Remarks: Optional[str] = Field(None, description="备注")
    CommodityDetailList: Optional[List[CommodityDetail] | None] = Field(
        None,
        description="发票商品明细列表，每个元素为单条商品明细模型"
    )
    TravelDetailList: Optional[List[TravelDetail] | None] = Field(
        None,
        description="出行明细列表，每个元素为单条出行明细模型"
    )


class QuotaInvoiceResponse(BaseModel):
    """定额发票识别结果模型（英文key）"""
    InvoiceCode: Optional[str] = Field(None, description="发票代码")
    InvoiceNum: Optional[str] = Field(None, description="发票号码")
    InvoiceRate: Optional[str] = Field(None, description="金额")
    InvoiceRateLowercase: Optional[str] = Field(None, description="发票金额小写")
    Location: Optional[str] = Field(None, description="发票所在地")
    Province: Optional[str] = Field(None, description="省")
    City: Optional[str] = Field(None, description="市")


class TripDetail(BaseModel):
    """飞机行程详情对象模型"""
    StartingStation: Optional[str] = Field(None, description="始发站")
    DestinationStation: Optional[str] = Field(None, description="目的站")
    Carrier: Optional[str] = Field(None, description="承运人")
    Flight: Optional[str] = Field(None, description="航班号")
    Class: Optional[str] = Field(None, description="座位等级")
    Date: Optional[str] = Field(None, description="日期")
    Time: Optional[str] = Field(None, description="时间")
    FareBasis: Optional[str] = Field(None, description="客票级别")
    EffectiveDate: Optional[str] = Field(None, description="客票生效日期")
    ExpirationDate: Optional[str] = Field(None, description="有效期截止日期")
    Allow: Optional[str] = Field(None, description="免费行李")


class AirTicketResponse(BaseModel):
    """飞机行程单识别结果模型"""
    InvoiceTypeOrg: Optional[str] = Field(None, description="发票名称")
    Name: Optional[str] = Field(None, description="姓名")
    TicketNumber: Optional[str] = Field(None, description="电子客票号码")
    Fare: Optional[str] = Field(None, description="票价")
    DevFund: Optional[str] = Field(None, description="民航发展基金/机建费")
    FuelSurcharge: Optional[str] = Field(None, description="燃油附加费")
    OtherTax: Optional[str] = Field(None, description="其他税费")
    TicketRates: Optional[str] = Field(None, description="合计金额")
    IssuedDate: Optional[str] = Field(None, description="填开日期")
    IdNum: Optional[str] = Field(None, description="身份证号")
    IssuedBy: Optional[str] = Field(None, description="填开单位")
    SerialNumber: Optional[str] = Field(None, description="印刷序号")
    Insurance: Optional[str] = Field(None, description="保险费")
    AgentCode: Optional[str] = Field(None, description="销售单位号")
    Endorsement: Optional[str] = Field(None, description="签注")
    Ck: Optional[str] = Field(None, description="验证码")
    InvoiceNum: Optional[str] = Field(None, description="发票号码")
    CommodityTaxRate: Optional[str] = Field(None, description="增值税税率")
    CommodityTax: Optional[str] = Field(None, description="增值税税额")
    PurchaserName: Optional[str] = Field(None, description="购买方名称")
    PurchaserRegisterNum: Optional[str] = Field(None, description="统一社会信用代码/纳税人识别号")
    Identification: Optional[str] = Field(None, description="国内国际标识")
    InvoiceStatus: Optional[str] = Field(None, description="开票状态")
    Tip: Optional[str] = Field(None, description="提示信息")
    TripDetailList: Optional[List[TripDetail]] = Field(None, description="飞机行程明细列表")


class TrainTicketResponse(BaseModel):
    """火车票识别结果模型"""
    InvoiceTypeOrg: Optional[str] = Field(None, description="发票名称")
    TicketNum: Optional[str] = Field(None, description="车票号")
    StartingStation: Optional[str] = Field(None, description="始发站")
    TrainNum: Optional[str] = Field(None, description="车次号")
    DestinationStation: Optional[str] = Field(None, description="到达站")
    Date: Optional[str] = Field(None, description="出发日期")
    TicketRates: Optional[str] = Field(None, description="车票金额")
    SeatCategory: Optional[str] = Field(None, description="席别")
    Name: Optional[str] = Field(None, description="乘客姓名")
    IdNum: Optional[str] = Field(None, description="身份证号")
    SerialNumber: Optional[str] = Field(None, description="序列号")
    SalesStation: Optional[str] = Field(None, description="售站")
    Time: Optional[str] = Field(None, description="时间")
    SeatNum: Optional[str] = Field(None, description="座位号")
    RefundFlag: Optional[str] = Field(None, description="退票标识")
    InvoiceNum: Optional[str] = Field(None, description="发票号码")
    InvoiceDate: Optional[str] = Field(None, description="开票日期")
    Fare: Optional[str] = Field(None, description="不含税金额")
    TaxRate: Optional[str] = Field(None, description="税率")
    Tax: Optional[str] = Field(None, description="税额")
    ElecTicketNum: Optional[str] = Field(None, description="电子客票号")


class APIResponse(BaseModel):
    """统一成功响应"""
    code: int = Field(200, description="响应码")
    message: str = Field("success", description="响应信息")
    data: Optional[List[TaxiInvoiceResponse] | VATInvoiceResponse |
                   QuotaInvoiceResponse | AirTicketResponse |
                   TrainTicketResponse] = Field(None, description="识别结果列表")


class APIErrorResponse(BaseModel):
    """统一错误响应"""
    code: int = Field(..., description="错误码")
    message: str = Field(..., description="错误信息")
    detail: Optional[str] = Field(None, description="错误详情")
