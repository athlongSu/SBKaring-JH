# singbox-sub-aggregator

每天北京时间 13:00 聚合公开 sing-box 节点源，去重、TCP 测活、优选 80 个节点，生成防 DNS 泄漏并针对中国大陆网络优化的 sing-box 配置。

## 输出

- GitHub 仓库文件：`output/singbox.json`
- GitHub Actions artifact：`singbox-config`
- 坚果云 WebDAV：默认 `/singbox/singbox.json`

公开仓库的 GitHub Raw 订阅地址：

```text
https://raw.githubusercontent.com/<owner>/<repo>/main/output/singbox.json