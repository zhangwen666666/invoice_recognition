package com.zw.response;

import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

// 基础API响应模型（所有接口通用）
@Data
@AllArgsConstructor
@NoArgsConstructor
public class BaseApiResponse<T> {
    private int code;
    private String message;
    @JsonProperty("data")
    private T data;
}
