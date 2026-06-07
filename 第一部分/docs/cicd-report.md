# 附加题2：CI/CD 流水线说明

## 1. 流水线目标

本项目使用 GitHub Actions 搭建端到端流水线，实现：

代码提交到 `main` 分支 -> 自动构建前端/后端 Docker 镜像 -> 推送到华为云 SWR -> 更新 Kubernetes Deployment 镜像 Tag -> 等待 Deployment 滚动发布完成。

流水线文件：`.github/workflows/swr-k8s-cicd.yml`

Kubernetes 清单目录：`k8s/`

## 2. GitHub Secrets 配置

在 GitHub 仓库 `Settings -> Secrets and variables -> Actions` 中配置以下 Secrets：

| Secret 名称 | 示例 | 说明 |
| --- | --- | --- |
| `SWR_REGISTRY` | `swr.cn-north-4.myhuaweicloud.com` | SWR 镜像仓库地址 |
| `SWR_NAMESPACE` | `your-namespace` | SWR 组织/命名空间 |
| `SWR_USERNAME` | `cn-north-4@xxxx` | SWR 登录用户名 |
| `SWR_PASSWORD` | `********` | SWR 登录密码或长期访问凭证 |
| `KUBE_CONFIG_B64` | `LS0t...` | Base64 编码后的 kubeconfig |

生成 `KUBE_CONFIG_B64` 的命令：

```bash
base64 -w 0 ~/.kube/config
```

如果在 Windows PowerShell 中生成，可使用：

```powershell
[Convert]::ToBase64String([IO.File]::ReadAllBytes("$env:USERPROFILE\.kube\config"))
```

## 3. 截图要求

### 3.1 流水线全部 Passed

进入 GitHub 仓库的 `Actions` 页面，打开最近一次 `Build Push SWR And Deploy` 运行记录，截图需要包含以下阶段均为绿色 Passed：

- `Checkout code`
- `Generate image tag`
- `Login to Huawei Cloud SWR`
- `Build and push backend image`
- `Build and push frontend image`
- `Configure SWR image pull secret`
- `Apply base manifests`
- `Update Kubernetes deployment images`
- `Wait for rollout`
- `Show deployment images`

### 3.2 Deployment 镜像 Tag 自动更新

流水线会使用 Git commit 的前 7 位作为镜像 Tag，例如：

```text
swr.cn-north-4.myhuaweicloud.com/your-namespace/cloud-course-backend:a1b2c3d
swr.cn-north-4.myhuaweicloud.com/your-namespace/cloud-course-frontend:a1b2c3d
```

验证命令：

```bash
kubectl get deployment backend frontend -o wide
kubectl describe deployment backend | grep Image
kubectl describe deployment frontend | grep Image
```

截图中应展示 Deployment 的镜像已经从旧 Tag 变成最新提交对应的 Tag。

## 4. 持续集成 vs 持续部署

持续集成（Continuous Integration, CI）强调代码提交后的自动化检查与构建。开发者提交代码后，系统自动拉取代码、安装依赖、运行测试、构建镜像，尽早发现编译错误、依赖问题和功能回归。

持续部署（Continuous Deployment, CD）强调将已经通过验证的软件自动发布到目标环境。流水线在镜像构建和推送成功后，自动更新 Kubernetes Deployment 的镜像 Tag，并等待滚动发布完成，使新版本无需人工手动部署即可上线。

本项目中，构建并推送前后端镜像属于 CI；更新 Kubernetes Deployment 并完成滚动发布属于 CD。

## 5. GitOps 核心理念

GitOps 的核心理念是以 Git 仓库作为系统期望状态的唯一事实来源。应用代码、Kubernetes 清单、镜像版本和环境配置都通过 Git 管理，任何变更都以提交、合并请求或 Pull Request 的形式审计和追踪。

GitOps 通常由集群内的自动化控制器持续比较 Git 中的期望状态与集群实际状态。如果发现差异，控制器会自动同步，使集群回到 Git 中声明的状态。这样可以获得可追溯、可回滚、声明式和自动化的部署流程。

本流水线采用 `kubectl set image` 直接更新集群，属于常见 CI/CD 做法；如果进一步 GitOps 化，可以让流水线只更新 Git 仓库中的 K8s 镜像 Tag，由 Argo CD 或 Flux 自动同步到集群。
