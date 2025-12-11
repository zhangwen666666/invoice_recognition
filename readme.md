# 一、项目结构

```reStructuredText
invoice_recognition_api/
├── api/                     # API接口模块
│   ├── routes.py            # API路由（出租车发票识别接口）
│   ├── schemas.py           # 请求/响应数据模型（Pydantic）
│   └── status_enum.py       # 响应状态码枚举类
├── detector/                # YOLO发票检测模块
│   └── yolo_detector.py     # 发票专用检测器（基于YOLO11）
├── extractor/               # OCR信息抽取模块（支持多发票类型扩展）
│   ├── air_ticket_extractor.py    # 飞机行程单专用抽取器
│   ├── base_extractor.py    # 抽取器基类（定义统一接口）
│   ├── quota_invoice_extractor.py # 定额发票专用抽取器
│   ├── taxi_invoice_extractor.py  # 出租车发票专用抽取器
│   ├── train_ticket_extractor.py  # 火车票专用抽取器
│   └── vat_invoice_extractor.py   # 增值税发票专用抽取器
├── utils/                   # 工具函数模块（格式转换、解码、错误处理）
│   ├── error_utils.py       # 自定义异常+统一响应
│   ├── image_utils.py       # 图像格式转换（OpenCV↔PIL、Base64解码等）
│   ├── log_utils.py         # 日志配置
│   └── parse_utils.py       # 数据解析工具类
├── config.py			     # 配置文件
├── main.py                  # 项目入口（启动API服务）
└── requirements.txt         # 项目依赖清单
```





# 二、API概述

该 API 基于 YOLO 目标检测和 HunyuanOCR 技术，提供发票结构化信息识别服务。支持上传图片（JPG/PNG/BMP）或 PDF 文件，自动检测发票区域并提取关键信息（如发票代码、金额、车牌号等），返回标准化 JSON 结果。

- **服务名称**：发票识别 API
- **版本**：1.0.0
- **基础 URL**：`http://{host}:{port}/api/invoice`（默认端口：18320，host 默认`0.0.0.0`）
- **开发框架**：FastAPI





# 三、接口详情

## 3.1 健康检查接口

用于监控 API 服务是否正常运行。

### 3.1.1 请求信息

- **接口路径**：`/health`
- **请求方法**：`GET`
- **请求参数**：无

### 3.1.2 响应信息

```json
{
  "status": "healthy",
  "message": "发票识别API运行正常"
}
```



## 3.2 出租车发票识别接口

上传包含出租车发票的图），返回识别到的结构化信息。

### 3.2.1 请求信息

- **接口路径**：`/taxi_invoice`
- **请求方法**：`POST`
- **Content-Type**：`multipart/form-data`（文件上传格式）
- **请求参数**：

| 参数名       | 类型 | 必选 | 描述                                           |
| ------------ | ---- | ---- | ---------------------------------------------- |
| `image_file` | 文件 | 是   | 包含出租车发票的文件，支持格式：JPG、PNG、JPEG |

### 3.2.2 响应信息

#### (1) 成功响应：

```json
{
  "code": 200,
  "message": "成功识别 2 张出租车发票",
  "data": [
    {
      "sequence": 1,
      "InvoiceCode": "131002360115",
      "InvoiceNum": "13642169",
      "TaxiNum": "AAB9175",
      "Date": "2024-06-20",
      "PickupTime": "13:46",
      "DropoffTime": "14:19",
      "Fare": "130.00",
      "FuelOilSurcharge": "0.00",
      "CallServiceSurcharge": null,
      "TotalFare": "130.00",
      "Location": "上海",
      "Province": null,
      "City": null,
      "PricePerkm": "4.10",
      "Distance": "34.7"
    },
    {
      "sequence": 2,
      "InvoiceCode": "112002060321",
      "InvoiceNum": "21793062",
      "TaxiNum": "E·14257",
      "Date": "2025-10-03",
      "PickupTime": "23:16",
      "DropoffTime": "23:47",
      "Fare": "59.00",
      "FuelOilSurcharge": "0.00",
      "CallServiceSurcharge": null,
      "TotalFare": "59.00",
      "Location": "天津",
      "Province": null,
      "City": null,
      "PricePerkm": null,
      "Distance": "14.2"
    }  
  ]
}
```

#### (2) 字段说明：

| 字段名                 | 类型   | 描述                   |
| ---------------------- | ------ | ---------------------- |
| `sequence`             | int    | 发票在文件中的顺序     |
| `InvoiceCode`          | string | 发票代码               |
| `InvoiceNum`           | string | 发票号码               |
| `TaxiNum`              | string | 车牌号                 |
| `Date`                 | string | 开票日期（YYYY-MM-DD） |
| `PickupTime`           | string | 上车时间               |
| `DropoffTime`          | string | 下车时间               |
| `Fare`                 | string | 金额（与总金额一致）   |
| `FuelOilSurcharge`     | string | 燃油附加费             |
| `CallServiceSurcharge` | string | 叫车服务费             |
| `TotalFare`            | string | 总金额（保留两位小数） |
| `Location`             | string | 开票城市               |
| `Province`             | string | 所属省份               |
| `City`                 | string | 所属城市               |
| `PricePerkm`           | string | 单价（元 / 公里）      |
| `Distance`             | string | 里程数（公里）         |



## 3.3 增值税发票识别接口

上传包含增值税发票的文件（图片或 PDF），返回识别到的结构化信息。

### 3.3.1 请求信息

- **接口路径**：`/vat_invoice`
- **请求方法**：`POST`
- **Content-Type**：`multipart/form-data`（文件上传格式）
- **请求参数**：

| 参数名       | 类型 | 必选 | 描述                                                    |
| ------------ | ---- | ---- | ------------------------------------------------------- |
| `input_file` | 文件 | 是   | 包含增值税发票的文件，支持格式：JPG、PNG、JPEG、pdf文件 |

### 3.3.2 响应信息

#### (1) 成功响应：

```json
{
  "code": 200,
  "message": "操作成功,识别出一张增值税发票",
  "data": {
    "ServiceType": "燃油附加费",
    "InvoiceType": "电子发票",
    "InvoiceNum": "25518876212015920578",
    "InvoiceCode": "130124********1235",
    "Date": "2025-06-23",
    "OnlinePay": null,
    "CompanySeal": "1",
    "PurchaserName": "天津科技大学",
    "PurchaserRegisterNum": "12120000401359524M",
    "PurchaserAddress": null,
    "PurchaserBank": null,
    "SellerName": "阿斯兰航空服务（上海）有限公司",
    "SellerRegisterNum": "SHA384/08322705",
    "SellerAddress": null,
    "SellerBank": null,
    "TotalAmount": "1060.00",
    "TotalTax": "50.00",
    "AmountInWords": "CNY 917.43",
    "AmountInFiguers": "1060.00",
    "NoteDrawer": null,
    "Payee": null,
    "Checker": null,
    "Remarks": null,
    "CommodityDetailList": null,
    "TravelDetailList": [
      {
        "PassengerName": "赵奥博",
        "PassengerIdNum": "130124********1235",
        "PassengerDate": "2023年06月21日",
        "PassengerDeparture": "海口",
        "PassengerArrival": "天津",
        "PassengerClass": "R",
        "PassengerVehicleType": null
      }
    ]
  }
}
```

```json
{
  "code": 200,
  "message": "操作成功,识别出一张增值税发票",
  "data": {
    "ServiceType": "运输服务*客运服务费",
    "InvoiceType": "电子发票(普通发票)",
    "InvoiceNum": "25427000000521495450",
    "InvoiceCode": null,
    "Date": "2025-11-19",
    "OnlinePay": null,
    "CompanySeal": "1",
    "PurchaserName": "天津津云首创科技发展有限公司",
    "PurchaserRegisterNum": "91120116328557195A",
    "PurchaserAddress": null,
    "PurchaserBank": null,
    "SellerName": "武汉风韵出行信息科技有限公司",
    "SellerRegisterNum": "91420111MA4KMT4L9C",
    "SellerAddress": null,
    "SellerBank": null,
    "TotalAmount": "10.78",
    "TotalTax": "0.32",
    "AmountInWords": "壹拾壹圆壹角整",
    "AmountInFiguers": "11.10",
    "NoteDrawer": "李舒娴",
    "Payee": null,
    "Checker": null,
    "Remarks": null,
    "CommodityDetailList": [
      {
        "CommodityName": "*运输服务*客运服务费",
        "CommodityType": null,
        "CommodityUnit": null,
        "CommodityPrice": "10.78",
        "CommodityNum": "1",
        "CommodityAmount": "10.78",
        "CommodityTaxRate": "3%",
        "CommodityTax": "0.32"
      }
    ],
    "TravelDetailList": null
  }
}
```

#### (2) 字段说明

| 字段名                 | 类型                          | 描述                               |
| ---------------------- | ----------------------------- | ---------------------------------- |
| `ServiceType`          | string                        | 发票消费类型                       |
| `InvoiceType`          | string                        | 发票种类                           |
| `InvoiceNum`           | string                        | 发票号码                           |
| `InvoiceCode`          | string                        | 发票代码                           |
| `Date`                 | string                        | 开票日期                           |
| `OnlinePay`            | string                        | 电子支付标识                       |
| `CompanySeal`          | string                        | 是否存在公司印章 (1 存在 0 不存在) |
| `PurchaserName`        | string                        | 购方名称                           |
| `PurchaserRegisterNum` | string                        | 购方纳税人识别号                   |
| `PurchaserAddress`     | string                        | 购方地址及电话                     |
| `PurchaserBank`        | string                        | 购方开户行及账号                   |
| `SellerName`           | string                        | 销售方名称                         |
| `SellerRegisterNum`    | string                        | 销售方纳税人识别号                 |
| `SellerAddress`        | string                        | 销售方地址及电话                   |
| `SellerBank`           | string                        | 销售方开户行及账号                 |
| `TotalAmount`          | string                        | 合计金额                           |
| `TotalTax`             | string                        | 合计税额                           |
| `AmountInWords`        | string                        | 大写价税合计                       |
| `AmountInFiguers`      | string                        | 小写价税合计                       |
| `NoteDrawer`           | string                        | 开票人                             |
| `Payee`                | string                        | 收款人                             |
| `Checker`              | string                        | 复核                               |
| `Remarks`              | string                        | 备注                               |
| `CommodityDetailList`  | List[CommodityDetail] \| None | 发票商品明细列表                   |
| `TravelDetailList`     | List[TravelDetail] \| None    | 出行明细列表                       |

CommodityDetailList是商品明细列表，如果当前发票是飞机票行程单，则为null。CommodityDetail的字段如下：

| 字段名             | 类型   | 描述     |
| ------------------ | ------ | -------- |
| `CommodityName`    | string | 项目名称 |
| `CommodityType`    | string | 规格型号 |
| `CommodityUnit`    | string | 单位     |
| `CommodityPrice`   | string | 单价     |
| `CommodityNum`     | string | 数量     |
| `CommodityAmount`  | string | 金额     |
| `CommodityTaxRate` | string | 税率     |
| `CommodityTax`     | string | 商品税额 |

TravelDetailList是出行明细列表，如果当前发票不是飞机票行程单，则为null。TravelDetail的字段如下：

| 字段名                 | 类型   | 描述         |
| ---------------------- | ------ | ------------ |
| `PassengerName`        | string | 出行人       |
| `PassengerIdNum`       | string | 有效身份证号 |
| `PassengerDate`        | string | 出行日期     |
| `PassengerDeparture`   | string | 出发地       |
| `PassengerArrival`     | string | 到达地       |
| `PassengerClass`       | string | 等级         |
| `PassengerVehicleType` | string | 交通工具类型 |



## 3.4 定额发票识别接口

上传包含定额发票的图片，返回识别到的结构化信息。

### 3.4.1 请求信息

- **接口路径**：`/quota_invoice`
- **请求方法**：`POST`
- **Content-Type**：`multipart/form-data`（文件上传格式）
- **请求参数**：

| 参数名       | 类型 | 必选 | 描述                                         |
| ------------ | ---- | ---- | -------------------------------------------- |
| `image_file` | 文件 | 是   | 包含定额发票的图片，支持格式：JPG、PNG、JPEG |

### 3.4.2 响应信息

#### (1) 成功响应：

```json
{
  "code": 200,
  "message": "操作成功,识别出一张定额发票",
  "data": {
    "InvoiceCode": "112002270102",
    "InvoiceNum": "03613898",
    "InvoiceRate": "伍元整",
    "InvoiceRateLowercase": "5.00",
    "Location": "天津",
    "Province": "天津",
    "City": null
  }
}
```

#### (2) 字段说明：

| 字段名                 | 类型   | 描述         |
| ---------------------- | ------ | ------------ |
| `InvoiceCode`          | string | 发票代码     |
| `InvoiceNum`           | string | 发票号码     |
| `InvoiceRate`          | string | 金额         |
| `InvoiceRateLowercase` | string | 发票金额小写 |
| `Location`             | string | 发票所在地   |
| `Province`             | string | 省           |
| `City`                 | string | 市           |



## 3.5 飞机行程单识别接口

上传包含飞机行程单的文件（图片或 PDF），返回识别到的结构化信息。

### 3.5.1 请求信息

- **接口路径**：`/air_ticket`
- **请求方法**：`POST`
- **Content-Type**：`multipart/form-data`（文件上传格式+ 表单参数专用格式）
- **请求参数**：

| 参数名         | 类型 | 必选 | 描述                                                     |
| -------------- | ---- | ---- | -------------------------------------------------------- |
| `input_file`   | 文件 | 是   | 包含飞机行程单的文件，支持格式：JPG、PNG、JPEG           |
| `multi_detect` | bool | 否   | 是否开启多航班信息识别功能(true或者false，默认值是false) |

### 3.5.2 响应信息

#### (1) 成功响应：

```json
{
  "code": 200,
  "message": "操作成功,识别出一张飞机行程单",
  "data": {
    "InvoiceTypeOrg": "电子发票（航空运输电子客票行程单）",
    "Name": "李桂莲",
    "TicketNumber": "7812106366297",
    "Fare": "CNY 655.96",
    "DevFund": "CNY 100.00",
    "FuelSurcharge": "CNY 27.52",
    "OtherTax": "CNY 0.00",
    "TicketRates": "CNY 845.00",
    "IssuedDate": "2025-11-12",
    "IdNum": "140104********1346",
    "IssuedBy": "中国东方航空股份有限公司",
    "SerialNumber": null,
    "Insurance": "XXX",
    "AgentCode": "SHA177/08686952",
    "Endorsement": "Q/不得签转/退改收费",
    "Ck": "4310",
    "InvoiceNum": "25318781112046064310",
    "CommodityTaxRate": "9%",
    "CommodityTax": "CNY 61.52",
    "PurchaserName": "天津科技大学",
    "PurchaserRegisterNum": "12120000401359524M",
    "Identification": "国内",
    "InvoiceStatus": "正常",
    "Tip": null,
    "TripDetailList": [
      {
        "StartingStation": "太原 武宿 T2",
        "DestinationStation": "昆明 长水",
        "Carrier": "东航",
        "Flight": "MU6087",
        "Class": "H",
        "Date": "2025年10月14日",
        "Time": "07:10",
        "FareBasis": "SUPH3",
        "EffectiveDate": null,
        "ExpirationDate": null,
        "Allow": "20K"
      },
      {
        "StartingStation": "昆明 长水",
        "DestinationStation": "西双版纳 嘎洒",
        "Carrier": "上航",
        "Flight": "EM9453",
        "Class": "H",
        "Date": "2025年10月14日",
        "Time": "12:00",
        "FareBasis": "SUPH3",
        "EffectiveDate": null,
        "ExpirationDate": null,
        "Allow": "20K"
      }
    ]
  }
}
```

#### (2) 字段说明：

| 字段名                 | 类型             | 描述                          |
| ---------------------- | ---------------- | ----------------------------- |
| `InvoiceTypeOrg`       | string           | 发票名称                      |
| `Name`                 | string           | 姓名                          |
| `TicketNumber`         | string           | 电子客票号码                  |
| `Fare`                 | string           | 票价                          |
| `DevFund`              | string           | 民航发展基金/机建费           |
| `FuelSurcharge`        | string           | 燃油附加费                    |
| `OtherTax`             | string           | 其他税费                      |
| `TicketRates`          | string           | 合计金额                      |
| `IssuedDate`           | string           | 填开日期                      |
| `IdNum`                | string           | 身份证号                      |
| `IssuedBy`             | string           | 填开单位                      |
| `SerialNumber`         | string           | 印刷序号                      |
| `Insurance`            | string           | 保险费                        |
| `AgentCode`            | string           | 销售单位号                    |
| `Endorsement`          | string           | 签注                          |
| `Ck`                   | string           | 验证码                        |
| `InvoiceNum`           | string           | 发票号码                      |
| `CommodityTaxRate`     | string           | 增值税税率                    |
| `CommodityTax`         | string           | 增值税税额                    |
| `PurchaserName`        | string           | 购买方名称                    |
| `PurchaserRegisterNum` | string           | 统一社会信用代码/纳税人识别号 |
| `Identification`       | string           | 国内国际标识                  |
| `InvoiceStatus`        | string           | 开票状态                      |
| `Tip`                  | string           | 提示信息                      |
| `TripDetailList`       | List[TripDetail] | 飞机行程明细列表              |

TripDetailList是飞机行程明细集合，里面存放了一个或者多个TripDetail对象，TripDetail的字段如下：

| 字段名               | 类型   | 描述           |
| -------------------- | ------ | -------------- |
| `StartingStation`    | string | 始发站         |
| `DestinationStation` | string | 目的站         |
| `Carrier`            | string | 承运人         |
| `Flight`             | string | 航班号         |
| `Class`              | string | 座位等级       |
| `Date`               | string | 日期           |
| `Time`               | string | 时间           |
| `FareBasis`          | string | 客票级别       |
| `EffectiveDate`      | string | 客票生效日期   |
| `ExpirationDate`     | string | 有效期截止日期 |
| `Allow`              | string | 免费行李       |



## 3.6 火车票识别接口

上传包含火车票的文件（图片或 PDF），返回识别到的结构化信息。

### 3.6.1 请求信息

- **接口路径**：`/train_ticket`
- **请求方法**：`POST`
- **Content-Type**：`multipart/form-data`（文件上传格式）
- **请求参数**：

| 参数名       | 类型 | 必选 | 描述                                                |
| ------------ | ---- | ---- | --------------------------------------------------- |
| `input_file` | 文件 | 是   | 包含火车票的文件，支持格式：JPG、PNG、JPEG、pdf文件 |

### 3.6.2 响应信息

#### (1) 成功响应：

```json
{
  "code": 200,
  "message": "操作成功,识别出一张飞机行程单",
  "data": {
    "InvoiceTypeOrg": "电子发票(铁路电子客票)",
    "TicketNum": "4302031978****7539",
    "StartingStation": "天津站",
    "TrainNum": "C2266",
    "DestinationStation": "北京南站",
    "Date": "2025-03-09",
    "TicketRates": "54.50",
    "SeatCategory": "二等座",
    "Name": "姚亚",
    "IdNum": "4302031978****7539",
    "SerialNumber": "1015763086022497581932025",
    "SalesStation": "天津科技大学",
    "Time": "20:12",
    "SeatNum": "03车04D号",
    "RefundFlag": null,
    "InvoiceNum": "25129110157000366839",
    "InvoiceDate": "2025-06-19",
    "Fare": null,
    "TaxRate": null,
    "Tax": null,
    "ElecTicketNum": "1015763086022497581932025"
  }
}
```

(2) 字段说明：

| 字段名               | 类型   | 描述       |
| -------------------- | ------ | ---------- |
| `InvoiceTypeOrg`     | string | 发票名称   |
| `TicketNum`          | string | 车票号     |
| `StartingStation`    | string | 始发站     |
| `TrainNum`           | string | 车次号     |
| `DestinationStation` | string | 到达站     |
| `Date`               | string | 出发日期   |
| `TicketRates`        | string | 车票金额   |
| `SeatCategory`       | string | 席别       |
| `Name`               | string | 乘客姓名   |
| `IdNum`              | string | 身份证号   |
| `SerialNumber`       | string | 序列号     |
| `SalesStation`       | string | 售站       |
| `Time`               | string | 时间       |
| `SeatNum`            | string | 座位号     |
| `RefundFlag`         | string | 退票标识   |
| `InvoiceNum`         | string | 发票号码   |
| `InvoiceDate`        | string | 开票日期   |
| `Fare`               | string | 不含税金额 |
| `TaxRate`            | string | 税率       |
| `Tax`                | string | 税额       |
| `ElecTicketNum`      | string | 电子客票号 |



# 四、错误码说明

| 状态码 | 错误信息示例             | 说明                                   |
| ------ | ------------------------ | -------------------------------------- |
| 400    | "请求参数/格式错误"      | 上传文件格式不在支持列表中             |
| 441    | "未检测到有效出租车发票" | YOLO 模型未识别到发票区域              |
| 442    | "PDF转为图片失败"        | PDF转图像的过程出现错误                |
| 520    | "模型加载失败"           | 服务端 YOLO、HunyuanOCR 模型初始化失败 |
| 521    | "OCR结果解析失败"        | 服务端 HunyuanOCR 模型解析失败         |
| 522    | "图片处理失败"           | 服务端对图片的处理失败                 |
| 523    | "发票处理失败"           | 其他原因导致的发票处理失败             |
| 524    | "服务器内部错误：xxx"    | 其他未捕获的服务端异常                 |
| 525    | "未找到提示词"           | HunyuanOCR模型在推理时缺乏提示词       |





# 五、java调用示例

## 5.1 添加依赖

首先在项目中引入 OkHttp（处理 HTTP 请求）和 Jackson（解析 JSON 响应）。

```xml
<!-- OkHttp -->
<dependency>
    <groupId>com.squareup.okhttp3</groupId>
    <artifactId>okhttp</artifactId>
    <version>4.12.0</version>
</dependency>

<!-- Jackson (JSON解析) -->
<dependency>
    <groupId>com.fasterxml.jackson.core</groupId>
    <artifactId>jackson-databind</artifactId>
    <version>2.15.2</version>
</dependency>

<!-- Lombok -->
<dependency>
    <groupId>org.projectlombok</groupId>
    <artifactId>lombok</artifactId>
    <version>1.18.38</version>
</dependency>
```

## 5.2 定义响应模型

根据 API 返回的 JSON 结构（参考`schemas.py`），创建对应的 Java 实体类用于解析响应。

### 1. 主响应类：

 `BaseApiResponse.java`

```java
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

// 基础API响应模型（所有接口通用）
@Data
@AllArgsConstructor
@NoArgsConstructor
public class BaseApiResponse<T> {
    private int code;
    private String message;
    @JsonProperty("data")
    private T data;
}
```

### 2. HTTP工具类

`HttpUtils.java`

```java
import okhttp3.OkHttpClient;
import com.fasterxml.jackson.databind.ObjectMapper;

import java.util.concurrent.TimeUnit;

public class HttpUtils {
    // 基础URL（根据实际部署修改host和port）
    public static final String BASE_URL = "http://localhost:18320/api/invoice";
    private static final OkHttpClient client = new OkHttpClient.Builder()
            .connectTimeout(30, TimeUnit.SECONDS)    // 连接超时：建立TCP连接的超时
            .readTimeout(120, TimeUnit.SECONDS)       // 读取超时：等待服务器响应的超时
            .writeTimeout(120, TimeUnit.SECONDS)      // 写入超时：发送请求数据的超时
            .callTimeout(360, TimeUnit.SECONDS)      // 总调用超时：包含所有阶段（可选）
            .build();;
    public static final ObjectMapper objectMapper = new ObjectMapper();
}
```

### 3. 出租车发票信息类 

`TaxiInvoiceData.java`

```java
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

/**
 * 出租车发票识别结果模型
 */
@Data
@AllArgsConstructor
@NoArgsConstructor
public class TaxiInvoiceData {
    @JsonProperty("sequence")
    private int sequence = 1; // 发票顺序（默认值1）

    @JsonProperty("InvoiceCode")
    private String invoiceCode; // 发票代码

    @JsonProperty("InvoiceNum")
    private String invoiceNum; // 发票号码

    @JsonProperty("TaxiNum")
    private String taxiNum; // 车牌号

    @JsonProperty("Date")
    private String date; // 开票日期

    @JsonProperty("PickupTime")
    private String pickupTime; // 上车时间

    @JsonProperty("DropoffTime")
    private String dropoffTime; // 下车时间

    @JsonProperty("Fare")
    private String fare; // 金额（与总金额一致）

    @JsonProperty("FuelOilSurcharge")
    private String fuelOilSurcharge; // 燃油附加费

    @JsonProperty("CallServiceSurcharge")
    private String callServiceSurcharge; // 叫车服务费

    @JsonProperty("TotalFare")
    private String totalFare; // 总金额

    @JsonProperty("Location")
    private String location; // 开票城市

    @JsonProperty("Province")
    private String province; // 省

    @JsonProperty("City")
    private String city; // 市

    @JsonProperty("PricePerkm")
    private String pricePerkm; // 单价

    @JsonProperty("Distance")
    private String distance; // 里程数
}
```

### 4. 增值税发票信息类

`VatInvoiceData.java`

```java
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;

/**
 * 增值税发票识别结果模型
 */
@Data
@AllArgsConstructor
@NoArgsConstructor
public class VatInvoiceData {
    @JsonProperty("ServiceType")
    private String serviceType; // 发票消费类型

    @JsonProperty("InvoiceType")
    private String invoiceType; // 发票种类

    @JsonProperty("InvoiceNum")
    private String invoiceNum; // 发票号码

    @JsonProperty("InvoiceCode")
    private String invoiceCode; // 发票代码

    @JsonProperty("Date")
    private String date; // 开票日期

    @JsonProperty("OnlinePay")
    private String onlinePay; // 电子支付标识

    @JsonProperty("CompanySeal")
    private String companySeal; // 是否存在公司印章(1存在0不存在)

    @JsonProperty("PurchaserName")
    private String purchaserName; // 购方名称

    @JsonProperty("PurchaserRegisterNum")
    private String purchaserRegisterNum; // 购方纳税人识别号

    @JsonProperty("PurchaserAddress")
    private String purchaserAddress; // 购方地址及电话

    @JsonProperty("PurchaserBank")
    private String purchaserBank; // 购方开户行及账号

    @JsonProperty("SellerName")
    private String sellerName; // 销售方名称

    @JsonProperty("SellerRegisterNum")
    private String sellerRegisterNum; // 销售方纳税人识别号

    @JsonProperty("SellerAddress")
    private String sellerAddress; // 销售方地址及电话

    @JsonProperty("SellerBank")
    private String sellerBank; // 销售方开户行及账号

    @JsonProperty("TotalAmount")
    private String totalAmount; // 合计金额

    @JsonProperty("TotalTax")
    private String totalTax; // 合计税额

    @JsonProperty("AmountInWords")
    private String amountInWords; // 大写价税合计

    @JsonProperty("AmountInFiguers")
    private String amountInFiguers; // 小写价税合计

    @JsonProperty("NoteDrawer")
    private String noteDrawer; // 开票人

    @JsonProperty("Payee")
    private String payee; // 收款人

    @JsonProperty("Checker")
    private String checker; // 复核

    @JsonProperty("Remarks")
    private String remarks; // 备注

    @JsonProperty("CommodityDetailList")
    private List<CommodityDetail> commodityDetailList; // 发票商品明细列表，每个元素为单条商品明细模型

    @JsonProperty("TravelDetailList")
    private List<TravelDetail> travelDetailList; // 出行明细列表，每个元素为单条出行明细模型
}

/**
 * 单条增值税发票商品明细模型
 */
@Data
@AllArgsConstructor
@NoArgsConstructor
class CommodityDetail {
    @JsonProperty("CommodityName")
    private String commodityName; // 项目名称

    @JsonProperty("CommodityType")
    private String commodityType; // 规格型号

    @JsonProperty("CommodityUnit")
    private String commodityUnit; // 单位

    @JsonProperty("CommodityPrice")
    private String commodityPrice; // 单价

    @JsonProperty("CommodityNum")
    private String commodityNum; // 数量

    @JsonProperty("CommodityAmount")
    private String commodityAmount; // 金额

    @JsonProperty("CommodityTaxRate")
    private String commodityTaxRate; // 税率

    @JsonProperty("CommodityTax")
    private String commodityTax; // 商品税额
}

/**
 * 单条增值税发票出行明细模型
 */
@Data
@AllArgsConstructor
@NoArgsConstructor
class TravelDetail {
    @JsonProperty("PassengerName")
    private String passengerName; // 出行人

    @JsonProperty("PassengerIdNum")
    private String passengerIdNum; // 有效身份证号

    @JsonProperty("PassengerDate")
    private String passengerDate; // 出行日期

    @JsonProperty("PassengerDeparture")
    private String passengerDeparture; // 出发地

    @JsonProperty("PassengerArrival")
    private String passengerArrival; // 到达地

    @JsonProperty("PassengerClass")
    private String passengerClass; // 等级

    @JsonProperty("PassengerVehicleType")
    private String passengerVehicleType; // 交通工具类型
}
```

### 5. 定额发票信息类

```java
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

/**
 * 定额发票识别结果模型
 */
@Data
@AllArgsConstructor
@NoArgsConstructor
public class QuotaInvoiceData {
    @JsonProperty("InvoiceCode")
    private String invoiceCode; // 发票代码

    @JsonProperty("InvoiceNum")
    private String invoiceNum; // 发票号码

    @JsonProperty("InvoiceRate")
    private String invoiceRate; // 金额

    @JsonProperty("InvoiceRateLowercase")
    private String invoiceRateLowercase; // 小写金额

    @JsonProperty("Location")
    private String location; // 发票所在地

    @JsonProperty("Province")
    private String province; // 省

    @JsonProperty("City")
    private String city; // 市

}
```

### 6. 飞机行程单信息类

```java
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;
/**
 * 飞机行程单识别结果模型
 */
@Data
@AllArgsConstructor
@NoArgsConstructor
public class AirTicketData {
    @JsonProperty("InvoiceTypeOrg")
    private String invoiceTypeOrg; // 发票名称

    @JsonProperty("Name")
    private String name; // 姓名

    @JsonProperty("TicketNumber")
    private String ticketNumber; // 电子客票号码

    @JsonProperty("Fare")
    private String fare; // 票价

    @JsonProperty("DevFund")
    private String devFund; // 民航发展基金/机建费

    @JsonProperty("FuelSurcharge")
    private String fuelSurcharge; // 燃油附加费

    @JsonProperty("OtherTax")
    private String otherTax; // 其他税费

    @JsonProperty("TicketRates")
    private String ticketRates; // 合计金额

    @JsonProperty("IssuedDate")
    private String issuedDate; // 填开日期

    @JsonProperty("IdNum")
    private String idNum; // 身份证号

    @JsonProperty("IssuedBy")
    private String issuedBy; // 填开单位

    @JsonProperty("SerialNumber")
    private String serialNumber; // 印刷序号

    @JsonProperty("Insurance")
    private String insurance; // 保险费

    @JsonProperty("AgentCode")
    private String agentCode; // 销售单位号

    @JsonProperty("Endorsement")
    private String endorsement; // 签注

    @JsonProperty("Ck")
    private String ck; // 验证码

    @JsonProperty("InvoiceNum")
    private String invoiceNum; // 发票号码

    @JsonProperty("CommodityTaxRate")
    private String commodityTaxRate; // 增值税税率

    @JsonProperty("CommodityTax")
    private String commodityTax; // 增值税税额

    @JsonProperty("PurchaserName")
    private String purchaserName; // 购买方名称

    @JsonProperty("PurchaserRegisterNum")
    private String purchaserRegisterNum; // 统一社会信用代码/纳税人识别号

    @JsonProperty("Identification")
    private String identification; // 国内国际标识

    @JsonProperty("InvoiceStatus")
    private String invoiceStatus; // 开票状态

    @JsonProperty("Tip")
    private String tip; // 提示信息

    @JsonProperty("TripDetailList")
    private List<TripDetail> tripDetailList; // 飞机行程明细列表
}

/**
 * 行程明细子模型（多段航班时使用）
 */
@Data
@AllArgsConstructor
@NoArgsConstructor
class TripDetail {
    @JsonProperty("StartingStation")
    private String startingStation; // 始发站

    @JsonProperty("DestinationStation")
    private String destinationStation; // 目的站

    @JsonProperty("Carrier")
    private String carrier; // 承运人

    @JsonProperty("Flight")
    private String flight; // 航班号

    @JsonProperty("Class")
    private String clazz; // 座位等级

    @JsonProperty("Date")
    private String date; // 日期

    @JsonProperty("Time")
    private String time; // 时间

    @JsonProperty("FareBasis")
    private String fareBasis; // 客票级别

    @JsonProperty("EffectiveDate")
    private String effectiveDate; // 客票生效日期

    @JsonProperty("ExpirationDate")
    private String expirationDate; // 有效期截止日期

    @JsonProperty("Allow")
    private String allow; // 免费行李
}
```

### 7. 火车票信息类

```java
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

/**
 * 火车票识别结果模型
 */
@Data
@AllArgsConstructor
@NoArgsConstructor
public class TrainTicketData {
    @JsonProperty("InvoiceTypeOrg")
    private String invoiceTypeOrg; // 发票名称

    @JsonProperty("TicketNum")
    private String ticketNum; // 车票号

    @JsonProperty("StartingStation")
    private String startingStation; // 始发站

    @JsonProperty("TrainNum")
    private String trainNum; // 车次号

    @JsonProperty("DestinationStation")
    private String destinationStation; // 到达站

    @JsonProperty("Date")
    private String date; // 出发日期

    @JsonProperty("TicketRates")
    private String ticketRates; // 车票金额

    @JsonProperty("SeatCategory")
    private String seatCategory; // 席别

    @JsonProperty("Name")
    private String name; // 乘客姓名

    @JsonProperty("IdNum")
    private String idNum; // 身份证号

    @JsonProperty("SerialNumber")
    private String serialNumber; // 序列号

    @JsonProperty("SalesStation")
    private String salesStation; // 售站

    @JsonProperty("Time")
    private String time; // 时间

    @JsonProperty("SeatNum")
    private String seatNum; // 座位号

    @JsonProperty("RefundFlag")
    private String refundFlag; // 退票标识

    @JsonProperty("InvoiceNum")
    private String invoiceNum; // 发票号码

    @JsonProperty("InvoiceDate")
    private String invoiceDate; // 开票日期

    @JsonProperty("Fare")
    private String fare; // 不含税金额

    @JsonProperty("TaxRate")
    private String taxRate; // 税率

    @JsonProperty("Tax")
    private String tax; // 税额

    @JsonProperty("ElecTicketNum")
    private String elecTicketNum; // 电子客票号
}
```



## 5.3 实现API调用工具类

### 5.3.1 出租车发票识别接口

使用 OkHttp 发送 POST 请求上传文件，并解析响应结果。`TaxiInvoiceClient.java`

```java
import okhttp3.*;

import java.io.File;
import java.io.IOException;
import java.util.List;

public class TaxiInvoiceClient {

    // 出租车发票识别接口路径
    private static final String TAXI_INVOICE_URL = HttpUtils.BASE_URL + "/taxi_invoice";

    /**
     * 调用出租车发票识别接口
     *
     * @param filePath 本地发票文件路径
     * @return 识别结果
     * @throws IOException 网络或文件错误
     */
    public static BaseApiResponse<List<TaxiInvoiceData>> recognizeTaxiInvoice(String filePath) throws IOException {
        File file = new File(filePath);
        // 构建文件上传请求体
        RequestBody requestBody = new MultipartBody.Builder()
                .setType(MultipartBody.FORM)
                .addFormDataPart(
                        "image_file",  // 与接口参数名一致
                        file.getName(),
                        RequestBody.create(file, MediaType.parse("application/octet-stream"))
                )
                .build();

        // 构建POST请求
        Request request = new Request.Builder()
                .url(TAXI_INVOICE_URL)
                .post(requestBody)
                .build();

        // 发送请求并解析响应
        try (Response response = HttpUtils.client.newCall(request).execute()) {
            if (!response.isSuccessful()) {
                throw new IOException("出租车发票识别请求失败: " + response.code() + " " + response.message());
            }
            assert response.body() != null;
            return HttpUtils.objectMapper.readValue(response.body().string(),
                    HttpUtils.objectMapper.getTypeFactory().constructParametricType(
                            BaseApiResponse.class,
                            HttpUtils.objectMapper.getTypeFactory().constructCollectionType(List.class, TaxiInvoiceData.class)
                    ));
        }
    }

    // 测试方法
    public static void main(String[] args) {
        try {
            // 替换为实际发票文件路径
            String filePath = "D:\\datasets\\remain\\img_101.jpg";
            BaseApiResponse<List<TaxiInvoiceData>> result = recognizeTaxiInvoice(filePath);

            if (result.getCode() == 200) {
                System.out.println("识别成功，共" + result.getData().size() + "张发票");
                if (!result.getData().isEmpty()) {
                    List<TaxiInvoiceData> invoiceList = result.getData();
                    for (int i = 1; i <= invoiceList.size(); i++) {
                        System.out.println("第" + i + "张发票信息如下：");
                        System.out.println(invoiceList.get(i - 1));
                        System.out.println("--------------------------------------------------");
                    }
                }
            } else {
                System.out.println("识别失败: " + result.getMessage());
            }
        } catch (IOException e) {
            e.printStackTrace();
        }
    }
}
```



### 5.3.2 增值税发票识别接口

`VatInvoiceClient`

```java
import okhttp3.*;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.io.File;
import java.io.IOException;
import java.util.List;

public class VatInvoiceClient {

    // 增值税发票识别接口路径
    private static final String VAT_INVOICE_URL = HttpUtils.BASE_URL + "/vat_invoice";

    /**
     * 调用增值税发票识别接口
     * @param filePath 本地发票文件路径
     * @return 识别结果
     * @throws IOException 网络或文件错误
     */
    public static BaseApiResponse<VatInvoiceData> recognizeVatInvoice(String filePath) throws IOException {
        File file = new File(filePath);
        // 构建文件上传请求体
        RequestBody requestBody = new MultipartBody.Builder()
                .setType(MultipartBody.FORM)
                .addFormDataPart(
                        "input_file",  // 与接口参数名一致
                        file.getName(),
                        RequestBody.create(file, MediaType.parse("application/octet-stream"))
                )
                .build();

        // 构建POST请求
        Request request = new Request.Builder()
                .url(VAT_INVOICE_URL)
                .post(requestBody)
                .build();

        // 发送请求并解析响应
        try (Response response = HttpUtils.client.newCall(request).execute()) {
            if (!response.isSuccessful()) {
                throw new IOException("增值税发票识别请求失败: " + response.code() + " " + response.message());
            }
            assert response.body() != null;
            return HttpUtils.objectMapper.readValue(response.body().string(),
                    HttpUtils.objectMapper.getTypeFactory().constructParametricType(BaseApiResponse.class, VatInvoiceData.class));
        }
    }


    // 测试方法
    public static void main(String[] args) {
        try {
            // 替换为实际发票文件路径
            String filePath = "D:\\datasets\\vat\\invoice_multi.pdf";
            BaseApiResponse<VatInvoiceData> result = recognizeVatInvoice(filePath);

            if (result.getCode() == 200) {
                System.out.println("识别成功: ");
                VatInvoiceData invoice = result.getData();
                System.out.println(invoice);
            } else {
                System.out.println("识别失败: " + result.getMessage());
            }
        } catch (IOException e) {
            e.printStackTrace();
        }
    }
}
```



### 5.3.3 定额发票识别接口

```java
import okhttp3.*;
import java.io.File;
import java.io.IOException;

/**
 * 定额发票识别接口客户端
 */
public class QuotaInvoiceClient {
    // 定额发票识别接口路径（基于基础URL）
    private static final String QUOTA_INVOICE_URL = HttpUtils.BASE_URL + "/quota_invoice";

    /**
     * 调用定额发票识别接口
     * @param filePath 本地定额发票文件路径（支持JPG/PNG/JPEG）
     * @return 识别结果响应
     * @throws IOException 网络或文件错误
     */
    public static BaseApiResponse<QuotaInvoiceData> recognizeQuotaInvoice(String filePath) throws IOException {
        File file = new File(filePath);
        // 验证文件是否存在
        if (!file.exists()) {
            throw new IOException("文件不存在: " + filePath);
        }

        // 构建文件上传请求体（multipart/form-data）
        RequestBody requestBody = new MultipartBody.Builder()
                .setType(MultipartBody.FORM)
                .addFormDataPart(
                        "image_file",  // 接口参数名，与服务端保持一致
                        file.getName(),
                        RequestBody.create(file, MediaType.parse("application/octet-stream"))
                )
                .build();

        // 构建POST请求
        Request request = new Request.Builder()
                .url(QUOTA_INVOICE_URL)
                .post(requestBody)
                .build();

        // 发送请求并解析响应
        try (Response response = HttpUtils.client.newCall(request).execute()) {
            if (!response.isSuccessful()) {
                throw new IOException("定额发票识别请求失败: " + response.code() + " " + response.message());
            }
            assert response.body() != null;
            // 解析JSON响应为通用响应模型+定额发票数据
            return HttpUtils.objectMapper.readValue(
                    response.body().string(),
                    HttpUtils.objectMapper.getTypeFactory().constructParametricType(
                            BaseApiResponse.class,
                            QuotaInvoiceData.class
                    )
            );
        }
    }

    // 测试方法
    public static void main(String[] args) {
        try {
            // 替换为实际的定额发票文件路径
            String filePath = "D:\\datasets\\quota\\2.jpg";
            BaseApiResponse<QuotaInvoiceData> result = recognizeQuotaInvoice(filePath);

            if (result.getCode() == 200) {
                System.out.println("识别成功: " + result.getMessage());
                QuotaInvoiceData invoice = result.getData();
                System.out.println(invoice);
            } else {
                System.out.println("识别失败: " + result.getMessage());
            }
        } catch (IOException e) {
            e.printStackTrace();
        }
    }
}
```



### 5.3.4 飞机行程单识别接口

```java
import okhttp3.*;
import java.io.File;
import java.io.IOException;

public class AirTicketClient {
    // 飞机行程单识别接口路径（基于基础URL）
    private static final String AIR_TICKET_URL = HttpUtils.BASE_URL + "/air_ticket";


    /**
     * 调用飞机行程单识别接口
     * @param filePath 本地发票文件路径
     * @param multiDetect 是否启用识别多段行程
     * @return 识别结果
     * @throws IOException 网络或文件错误
     */
    public static BaseApiResponse<AirTicketData> recognizeAirTicket(String filePath, boolean multiDetect) throws IOException {
        // 1. 准备文件和参数
        File file = new File(filePath);

        // 2. 构建请求体
        RequestBody fileBody = RequestBody.create(file, MediaType.parse("application/octet-stream"));
        MultipartBody requestBody = new MultipartBody.Builder()
                .setType(MultipartBody.FORM)
                .addFormDataPart("input_file", file.getName(), fileBody)
                .addFormDataPart("multi_detect", String.valueOf(multiDetect))
                .build();

        // 3. 发送请求
        Request request = new Request.Builder()
                .url(AIR_TICKET_URL)
                .post(requestBody)
                .build();

        // 4. 发送请求并解析响应
        try (Response response = HttpUtils.client.newCall(request).execute()) {
            if (!response.isSuccessful()) {
                throw new IOException("飞机行程单识别请求失败: " + response.code() + " " + response.message());
            }
            assert response.body() != null;
            return HttpUtils.objectMapper.readValue(response.body().string(),
                    HttpUtils.objectMapper.getTypeFactory().constructParametricType(
                            BaseApiResponse.class,
                            AirTicketData.class
                    ));
        }
    }

    public static void main(String[] args) throws IOException {
        try {
            // 替换为实际发票文件路径
            String filePath = "D:\\datasets\\air\\multi\\10.jpg";
            boolean multiDetect = true;
            BaseApiResponse<AirTicketData> result = recognizeAirTicket(filePath, multiDetect);

            if (result.getCode() == 200) {
                System.out.println("识别成功: ");
                AirTicketData invoice = result.getData();
                System.out.println(invoice);
            } else {
                System.out.println("识别失败: " + result.getMessage());
            }
        } catch (IOException e) {
            e.printStackTrace();
        }
    }
}
```

### 5.3.5 火车票识别接口

```java
import okhttp3.*;

import java.io.File;
import java.io.IOException;

public class TrainTicketClient {

    // 火车票识别接口路径
    private static final String TRAIN_TICKET_URL = HttpUtils.BASE_URL + "/train_ticket";

    /**
     * 调用火车票票识别接口
     * @param filePath 本地发票文件路径
     * @return 识别结果
     * @throws IOException 网络或文件错误
     */
    public static BaseApiResponse<TrainTicketData> recognizeVatInvoice(String filePath) throws IOException {
        File file = new File(filePath);
        // 构建文件上传请求体
        RequestBody requestBody = new MultipartBody.Builder()
                .setType(MultipartBody.FORM)
                .addFormDataPart(
                        "input_file",  // 与接口参数名一致
                        file.getName(),
                        RequestBody.create(file, MediaType.parse("application/octet-stream"))
                )
                .build();

        // 构建POST请求
        Request request = new Request.Builder()
                .url(TRAIN_TICKET_URL)
                .post(requestBody)
                .build();

        // 发送请求并解析响应
        try (Response response = HttpUtils.client.newCall(request).execute()) {
            if (!response.isSuccessful()) {
                throw new IOException("火车票识别请求失败: " + response.code() + " " + response.message());
            }
            assert response.body() != null;
            return HttpUtils.objectMapper.readValue(response.body().string(),
                    HttpUtils.objectMapper.getTypeFactory().constructParametricType(BaseApiResponse.class, TrainTicketData.class));
        }
    }


    // 测试方法
    public static void main(String[] args) {
        try {
            // 替换为实际发票文件路径
            String filePath = "D:\\datasets\\train\\1.jpg";
            BaseApiResponse<TrainTicketData> result = recognizeVatInvoice(filePath);

            if (result.getCode() == 200) {
                System.out.println("识别成功: ");
                TrainTicketData ticket = result.getData();
                System.out.println(ticket);
            } else {
                System.out.println("识别失败: " + result.getMessage());
            }
        } catch (IOException e) {
            e.printStackTrace();
        }
    }
}
```

