package com.zw.client;

import com.zw.data.QuotaInvoiceData;
import com.zw.response.BaseApiResponse;
import com.zw.util.HttpUtils;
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
