package com.zw.data;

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