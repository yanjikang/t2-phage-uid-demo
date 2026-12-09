# T2-Phage UID 权限演示

这是受 T2-Phage OS 启发的独立参考演示。两个非 root Linux 身份各自能读取自己的合成测试文件；读取对方的文件时，由内核拒绝访问。

[English](README.md) | **简体中文**

## 运行演示

使用支持 Linux 容器的 Docker，并确保本地有 Python 3.12 镜像（没有时可先执行 `docker pull python:3.12-slim`）。在仓库目录的 POSIX 终端执行：

```sh
docker run --rm --pull=never --network=none --read-only \
  --cap-drop=ALL --cap-add=CHOWN --cap-add=SETUID --cap-add=SETGID \
  --security-opt=no-new-privileges --tmpfs /tmp:rw,nosuid,nodev,noexec \
  -e PYTHONDONTWRITEBYTECODE=1 -v "$PWD:/app:ro" -w /app \
  python:3.12-slim python uid_demo.py
```

启动器在容器临时空间生成两个权限为 0600 的文件，分别交给数字 UID 10001 和 10002，再用对应的非 root UID/GID（不带附加组）实际读取。不使用宿主账户、私有项目文件或网络。两次所有者读取成功、两次跨 UID 读取被内核以 `EACCES` 拒绝，才算通过；异常结果返回非零退出码。

### Windows PowerShell 命令

在仓库目录打开 PowerShell，Docker Desktop 使用 Linux 容器模式：

```powershell
docker run --rm --pull=never --network=none --read-only --cap-drop=ALL --cap-add=CHOWN --cap-add=SETUID --cap-add=SETGID --security-opt=no-new-privileges --tmpfs /tmp:rw,nosuid,nodev,noexec -e PYTHONDONTWRITEBYTECODE=1 -v "$((Get-Location).Path):/app:ro" -w /app python:3.12-slim python uid_demo.py
```

已用 Docker Desktop 的 Linux 引擎 29.9.2 实测，下列四项读取结果全部吻合。

### 预期输出

```text
PASS: UID 10001 accessing UID 10001 fixture: read OK
PASS: UID 10001 accessing UID 10002 fixture: denied (EACCES)
PASS: UID 10002 accessing UID 10001 fixture: denied (EACCES)
PASS: UID 10002 accessing UID 10002 fixture: read OK
```

把最后的 `python uid_demo.py` 换成 `python -B -m unittest -v` 可以跑入口测试。非容器环境会明确跳过真实读取矩阵。请不要用宿主机的 sudo 或特权容器运行。运行时必须允许在容器内切换这两个数字身份。

## 验证范围

这是早期演示（v0.1.0），不是原 OS、部署包或候选发布版。只验证两个合成文件的 Linux 自主访问控制读取规则，不证明能隔离高权限进程，也不构成生产安全认证。采用 MIT 许可证。

## 项目星标

[查看 GitHub 真实星标记录](https://github.com/yanjikang/t2-phage-uid-demo/stargazers)
