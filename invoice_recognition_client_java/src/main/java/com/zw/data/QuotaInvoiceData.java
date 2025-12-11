package com.zw.data;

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