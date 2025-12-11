package com.zw.data;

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
