package com.zw.util;

import okhttp3.OkHttpClient;
import com.fasterxml.jackson.databind.ObjectMapper;

import java.util.concurrent.TimeUnit;

public class HttpUtils {
    // 基础URL（根据实际部署修改host和port）
    public static final String BASE_URL = "http://192.168.18.202:18320/api/invoice";
    public static final OkHttpClient client = new OkHttpClient.Builder()
            .connectTimeout(30, TimeUnit.SECONDS)    // 连接超时：建立TCP连接的超时
            .readTimeout(120, TimeUnit.SECONDS)       // 读取超时：等待服务器响应的超时
            .writeTimeout(120, TimeUnit.SECONDS)      // 写入超时：发送请求数据的超时
            .callTimeout(360, TimeUnit.SECONDS)      // 总调用超时：包含所有阶段（可选）
            .build();;
    public static final ObjectMapper objectMapper = new ObjectMapper();
}