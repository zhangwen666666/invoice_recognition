package com.zw.client;

import com.zw.data.TrainTicketData;
import com.zw.response.BaseApiResponse;
import com.zw.util.HttpUtils;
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