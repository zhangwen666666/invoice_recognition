package com.zw.client;
import com.zw.data.AirTicketData;
import com.zw.response.BaseApiResponse;
import com.zw.util.HttpUtils;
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
