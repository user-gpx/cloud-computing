前端和后端分离的项目

后端应用和前端应用分别用dockerfile管理，并设置一个yml用于启动前端和后端。

前端请求通过nginx代理到后端api。

## 附加题2：CI/CD 流水线

已补充 GitHub Actions 流水线配置：`.github/workflows/swr-k8s-cicd.yml`。

流水线实现：

代码提交到 `main` -> 构建前端/后端镜像 -> 推送华为云 SWR -> 更新 Kubernetes Deployment 镜像 Tag -> 等待滚动发布完成。

Kubernetes 清单位于 `k8s/`，报告说明和截图要求见 `docs/cicd-report.md`。
