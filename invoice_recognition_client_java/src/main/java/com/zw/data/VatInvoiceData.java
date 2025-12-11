package com.zw.data;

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