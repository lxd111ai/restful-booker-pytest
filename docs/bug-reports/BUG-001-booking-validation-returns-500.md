# BUG-001：预约必填字段校验失败时返回 HTTP 500

| 字段 | 内容 |
| --- | --- |
| 接口 | `POST /booking` |
| 优先级 | P2（建议） |
| 状态 | 已复现，待服务端修复 |
| 环境 | 本地 Restful Booker Docker 服务 |

## 前置条件

服务已启动，可访问 `http://localhost:3001`。

## 复现步骤

发送创建预约请求，省略必填字段 `firstname`：

```json
{
  "lastname": "MissingFirstName",
  "totalprice": 100,
  "depositpaid": false,
  "bookingdates": {
    "checkin": "2030-01-10",
    "checkout": "2030-01-12"
  },
  "additionalneeds": ""
}
```

## 实际结果

服务返回 HTTP 500。测试用例 `test_invalid_booking_payload_is_rejected[missing_firstname]` 对当前服务行为进行回归观察。

## 预期结果

服务应返回清晰的客户端校验错误，例如 HTTP 400 或 422，并指出缺失字段；不应把请求数据错误报告为服务器内部错误。

## 影响

客户端无法区分无效请求和服务端故障，监控也可能把用户输入错误统计为服务异常。

## 备注

该缺陷在练习项目中作为被测服务的观察结果记录；没有修改 vendor 中的被测服务源码。
