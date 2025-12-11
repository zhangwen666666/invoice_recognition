package com.zw.client;

import com.zw.data.TaxiInvoiceData;
import com.zw.response.BaseApiResponse;
import com.zw.util.HttpUtils;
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
