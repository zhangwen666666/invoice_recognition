# 一、项目结构

```reStructuredText
invoice_recognition_api/
├── api/                     # API接口模块
│   ├── routes.py            # API路由（出租车发票识别接口）
│   └── schemas.py           # 请求/响应数据模型（Pydantic）
├── detector/                # YOLO发票检测模块
│   └── yolo_detector.py     # 发票专用检测器（基于YOLO11）
├── extractor/               # OCR信息抽取模块（支持多发票类型扩展）
│   ├── base_extractor.py    # 抽取器基类（定义统一接口）
│   └── taxi_invoice_extractor.py  # 出租车发票专用抽取器
├── utils/                   # 工具函数模块（格式转换、解码、错误处理）
│   ├── error_utils.py       # 自定义异常+统一响应
│   ├── image_utils.py       # 图像格式转换（OpenCV↔PIL、Base64解码等）
│   ├── log_utils.py         # 日志配置
│   └── parse_utils.py       # 数据解析工具类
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

上传包含出租车发票的文件（图片或 PDF），返回识别到的结构化信息。

### 3.2.1 请求信息

- **接口路径**：`/taxi`
- **请求方法**：`POST`
- **Content-Type**：`multipart/form-data`（文件上传格式）
- **请求参数**：

| 参数名       | 类型 | 必选 | 描述                                               |
| ------------ | ---- | ---- | -------------------------------------------------- |
| `image_file` | 文件 | 是   | 包含出租车发票的文件，支持格式：JPG、PNG、BMP、PDF |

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
    }，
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





# 四、错误码说明

| 状态码 | 错误信息示例             | 说明                                   |
| ------ | ------------------------ | -------------------------------------- |
| 400    | "请求参数/格式错误"      | 上传文件格式不在支持列表中             |
| 441    | "未检测到有效出租车发票" | YOLO 模型未识别到发票区域              |
| 520    | "模型加载失败"           | 服务端 YOLO、HunyuanOCR 模型初始化失败 |
| 521    | "OCR结果解析失败"        | 服务端 HunyuanOCR 模型解析失败         |
| 522    | "图片处理失败"           | 服务端对图片的处理失败                 |
| 523    | "发票处理失败"           | 其他原因导致的发票处理失败             |
| 522    | "服务器内部错误：xxx"    | 其他未捕获的服务端异常                 |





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
```

## 5.2 定义响应模型

根据 API 返回的 JSON 结构（参考`schemas.py`），创建对应的 Java 实体类用于解析响应。

### 1. 主响应类：

 `ApiResponse.java`

```java
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

public class ApiResponse {
    private int code;
    private String message;
    @JsonProperty("data")
    private List<TaxiInvoiceResponse> data;

    // Getters and Setters
    public int getCode() { return code; }
    public void setCode(int code) { this.code = code; }
    public String getMessage() { return message; }
    public void setMessage(String message) { this.message = message; }
    public List<TaxiInvoiceResponse> getData() { return data; }
    public void setData(List<TaxiInvoiceResponse> data) { this.data = data; }
}
```

### 2. 发票信息类 

`TaxiInvoiceResponse.java`

```java
import com.fasterxml.jackson.annotation.JsonProperty;

public class TaxiInvoiceResponse {
    private int sequence;
    @JsonProperty("InvoiceCode")
    private String invoiceCode;
    @JsonProperty("InvoiceNum")
    private String invoiceNum;
    @JsonProperty("TaxiNum")
    private String taxiNum;
    @JsonProperty("Date")
    private String date;
    @JsonProperty("PickupTime")
    private String pickupTime;
    @JsonProperty("DropoffTime")
    private String dropoffTime;
    @JsonProperty("Fare")
    private String fare;
    @JsonProperty("FuelOilSurcharge")
    private String fuelOilSurcharge;
    @JsonProperty("CallServiceSurcharge")
    private String callServiceSurcharge;
    @JsonProperty("TotalFare")
    private String totalFare;
    @JsonProperty("Location")
    private String location;
    @JsonProperty("Province")
    private String province;
    @JsonProperty("City")
    private String city;
    @JsonProperty("PricePerkm")
    private String pricePerkm;
    @JsonProperty("Distance")
    private String distance;

    // Getters and Setters (省略，需自行生成)
}
```

## 5.3 实现API调用工具类

使用 OkHttp 发送 POST 请求上传文件，并解析响应结果。

```java
import okhttp3.*;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.File;
import java.io.IOException;

public class InvoiceApiClient {
    private static final String API_URL = "http://localhost:18320/api/invoice/taxi"; // 替换为实际API地址
    private static final OkHttpClient client = new OkHttpClient();
    private static final ObjectMapper objectMapper = new ObjectMapper();

    /**
     * 调用出租车发票识别接口
     * @param filePath 本地发票图片/PDF路径
     * @return ApiResponse 识别结果
     * @throws IOException 网络或文件错误
     */
    public static ApiResponse recognizeTaxiInvoice(String filePath) throws IOException {
        // 构建文件请求体
        File file = new File(filePath);
        RequestBody requestBody = new MultipartBody.Builder()
                .setType(MultipartBody.FORM)
                .addFormDataPart(
                        "image_file",  // 与API接口的参数名一致（参考routes.py中的image_file）
                        file.getName(),
                        RequestBody.create(file, MediaType.parse("application/octet-stream"))
                )
                .build();

        // 构建请求
        Request request = new Request.Builder()
                .url(API_URL)
                .post(requestBody)
                .build();

        // 发送请求并处理响应
        try (Response response = client.newCall(request).execute()) {
            if (!response.isSuccessful()) {
                throw new IOException("API请求失败: " + response.code() + " " + response.message());
            }

            // 解析JSON响应
            assert response.body() != null;
            return objectMapper.readValue(response.body().string(), ApiResponse.class);
        }
    }

    // 测试方法
    public static void main(String[] args) {
        try {
            // 替换为实际的发票文件路径
            ApiResponse result = recognizeTaxiInvoice("D:/test_taxi_invoice.jpg");
            if (result.getCode() == 200) {
                System.out.println("识别成功，共" + result.getData().size() + "张发票");
                // 打印第一张发票信息
                if (!result.getData().isEmpty()) {
                    TaxiInvoiceResponse invoice = result.getData().get(0);
                    System.out.println("发票代码: " + invoice.getInvoiceCode());
                    System.out.println("总金额: " + invoice.getTotalFare());
                    System.out.println("车牌号: " + invoice.getTaxiNum());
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

