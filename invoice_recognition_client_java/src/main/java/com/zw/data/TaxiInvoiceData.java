package com.zw.data;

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