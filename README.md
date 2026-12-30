# chlors.cn 个人网站

## 当前部署

2026-12-30，使用 GitHub 主分支 `4812044` 构建。**阿里云本机预览已部署，公网未切换**。原 Cloudflare Pages 项目、DNS 和 OpenClaw 保持不变。当前没有在阿里云签发主站证书或开放 Web 入站端口。

| 项目 | 位置或状态 |
| --- | --- |
| 预览 | 仅监听服务器 `127.0.0.1:8080` |
| 版本 | `/srv/chlors.cn/current` 指向 `releases/4812044-preview` |
| 站点配置 | `/etc/nginx/snippets/chlors-site.inc`、`/etc/nginx/sites-available/chlors-preview` |
| 生产配置 | `/etc/nginx/sites-available/chlors-production` 已放置，未启用 |
| 证书 | 已安装 Certbot 和 DNS 插件，`certbot.timer` 已启用。签发和续签演练待完成 |
| 后台 | [Pages 控制台](https://chlors-s-home-page.pages.dev/console/)，登录、发布和上传继续在同一 Pages 域名内执行 |
| 在线状态 | `status.chlors.cn` 仍由原 Worker 提供 |

构建产生 55 个 HTML 页面。其中 50 个部署在 Nginx，5 个控制台页面保留在 Pages。已检查 1,430 个文件的响应和长度，核对 HTML、CSS、JS 正文和 MP3 分段读取。已验证 Pages 登录页与匿名登录状态接口，未提交密码、发文或上传音乐。

## 现在如何预览

在 Windows PowerShell 运行下面的命令。输入阿里云控制台显示的服务器公网 IPv4。沿用本机 OpenSSH 的现有身份，勿复制私钥到仓库。

```powershell
$serverIp = Read-Host '轻量应用服务器公网 IPv4'
ssh.exe -NT -o ExitOnForwardFailure=yes -L 127.0.0.1:18080:127.0.0.1:8080 "admin@$serverIp"
```

保持窗口开启，访问 [本机预览](http://127.0.0.1:18080/)。按 Ctrl+C 结束。无需放开 8080。状态 Worker 默认仅允许两个正式域名，预览时在线状态可能无法读取。点击控制台会离开预览地址，在 Pages 域名单独登录。

## 需要本人办理的备案

1. 在[工信部备案查询](https://beian.miit.gov.cn/)按域名 `chlors.cn` 查询。腾讯云注册或实名认证不等于 ICP 备案。没有网站备案记录时按阿里云校验结果选择首次备案或已有主体新增网站。若有有效的腾讯云网站备案，改办[接入备案](https://help.aliyun.com/zh/icp-filing/basic-icp-service/user-guide/registration-of-domain-names-that-have-completed-icp-filing-with-other-csps-on-alibaba-cloud)，保留原备案及原解析，接入通过前不要切流。
2. 确认域名持有人与备案主体一致，注册商符合要求，域名有效期大于 30 天，并核对省管局附加要求。中国内地轻量实例包年包月购买时长含续费累计至少 3 个月。[域名核验](https://help.aliyun.com/zh/icp-filing/basic-icp-service/user-guide/prepare-and-check-the-domain-name) · [服务器条件](https://help.aliyun.com/zh/icp-filing/basic-icp-service/user-guide/icp-filing-server-access-information-check)
3. **首次备案前安排停站**。先在 Cloudflare 记录现有 DNS、代理状态和 Pages 自定义域名。按[备案期间访问说明](https://help.aliyun.com/zh/icp-filing/the-influence-of-the-record-during-the-site-visit)关闭待备案网站，确认根域与 www 不再对外提供页面。下文列出了 Pages 解绑路径。不要将解析提前指到内地服务器。当前未代为关闭线上站点。
4. 用购买实例的账号登录[阿里云备案平台](https://beian.aliyun.com/)，点「开始备案」或「新增/接入其他服务」。选择网站，填 `chlors.cn`，按证件和实际情况填主体、所在地、网站名称、内容和联系方式。选择轻量应用服务器实例，上传要求的材料，本人完成手机人脸核验并提交。
5. 接听初审电话。收到工信部短信后，24 小时内到工信部网站「短信核验」完成验证。管局审核通过后记录完整网站备案号，包括末尾的网站序号。[个人网站流程](https://help.aliyun.com/zh/icp-filing/basic-icp-service/getting-started/quick-start-for-icp-filing-for-personal-websites)

## 审核通过后发布带备案号的版本

本机使用 PowerShell 7.4 或更高版本、Node.js 24 和 Python 3.14。在与 GitHub main 同步的 **Chlors-s-Home-Page** 仓库根目录执行。当前两份工作区的既有站点内容不同。首次使用新电脑先执行 `npm.cmd ci`。以下脚本上传静态文件，不上传源码、SSH 密钥或后台 Secrets。

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$serverIp = Read-Host '轻量应用服务器公网 IPv4'
$icp = Read-Host '已获批的完整网站备案号'
$version = Get-Date -Format 'yyyyMMdd-HHmmss'
$archive = Join-Path $env:TEMP "$version.tar"
if ((node -p "process.versions.node.split('.')[0]") -ne '24') { throw '请先切换本机 Node 24，见下文' }
npm.cmd run build
python -X utf8 deploy/aliyun/pack.py $archive --icp $icp
(Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash
scp.exe $archive "admin@${serverIp}:/srv/chlors.cn/incoming/"
Write-Output "版本号 $version"
ssh.exe "admin@$serverIp"
```

如 `node --version` 显示本机默认的 v20，先在本窗口执行 `$env:Path = "$env:LOCALAPPDATA\Programs\node-v24.22.1-win-x64;$env:Path"`，确认版本后再构建。打包工具将管理链接改向 Pages，只对阿里云发布包的首页添加备案号。内网测试可使用 `--preview` 代替 `--icp`，不用于公网。

在服务器 SSH 窗口运行下列 Bash 命令。输入上一步输出的版本和 SHA-256，保留当前版本路径用于回滚。仅解包本人构建并核验过的包。

```bash
set -eu
cd /srv/chlors.cn
read -rp '版本号 ' version
read -rp 'SHA-256 ' digest
[[ "$version" =~ ^[0-9]{8}-[0-9]{6}$ && "$digest" =~ ^[0-9A-Fa-f]{64}$ ]]
printf '%s  incoming/%s.tar\n' "$digest" "$version" | sha256sum -c -
mkdir "incoming/$version"
tar --no-same-owner --no-same-permissions -xf "incoming/$version.tar" -C "incoming/$version"
grep -q 'https://beian.miit.gov.cn/' "incoming/$version/index.html"
find "incoming/$version" -type d -exec chmod 755 {} +
find "incoming/$version" -type f -exec chmod 644 {} +
sudo chown -R root:root "incoming/$version"
sudo mv -T "incoming/$version" "releases/$version"
readlink current
sudo ln -s "releases/$version" "next-$version"
sudo mv -Tf "next-$version" current
curl -fsS http://127.0.0.1:8080/ | grep -oE 'https://beian.miit.gov.cn/[^<]*'
```

确认首页备案号和链接正确。后续 Pages 发文、上传音乐只会更新 GitHub 和 Pages，当前没有自动推送至阿里云。先同步 GitHub 最新内容，再重复本节发布。每份完整包约 1.66 GB，验收后按版本清理已解包的上传包和过期版本，保留可回滚的正式版本。

## 证书、端口和域名切换

### 1. 在改动主站 A 记录前签发证书

在 Cloudflare 个人资料 → API 令牌，创建仅限 `chlors.cn` 区域、权限为 Zone / DNS / Edit 的令牌。只在服务器上配置，保留供续期使用。不要粘贴到聊天或提交到 Git。[Certbot DNS 插件说明](https://certbot-dns-cloudflare.readthedocs.io/en/stable/)

首次配置时在服务器运行下列命令。按提示输入令牌和联系邮箱，阅读并确认签发条款。DNS 验证只需要临时 TXT 记录，无需先开放网站。

```bash
sudo -v
sudo install -d -m 700 /etc/letsencrypt/chlors
read -rsp 'Cloudflare DNS Token ' cf_token
echo
test -n "$cf_token" && printf 'dns_cloudflare_api_token = %s\n' "$cf_token" | sudo sh -c 'umask 077; cat > /etc/letsencrypt/chlors/cloudflare.ini'
unset cf_token
sudo chmod 600 /etc/letsencrypt/chlors/cloudflare.ini
sudo certbot certonly --dns-cloudflare \
  --dns-cloudflare-credentials /etc/letsencrypt/chlors/cloudflare.ini \
  --cert-name chlors.cn -d chlors.cn -d www.chlors.cn \
  --deploy-hook 'nginx -t && systemctl reload nginx'
sudo certbot renew --cert-name chlors.cn --dry-run
```

### 2. 启用生产配置并测试

证书签发成功、备案号已挂好后执行。只在首次启用时建立链接。若 `nginx -t` 报错，先移除本次新增的启用链接并排查，勿重载或切 DNS。

```bash
sudo ln -s /etc/nginx/sites-available/chlors-production /etc/nginx/sites-enabled/chlors-production
sudo nginx -t && sudo systemctl reload nginx
curl -fSI --resolve chlors.cn:443:127.0.0.1 https://chlors.cn/
curl -fSI --resolve www.chlors.cn:443:127.0.0.1 https://www.chlors.cn/
```

两次请求都应通过证书校验并返回 200。再执行 `sudo ufw allow 80/tcp` 和 `sudo ufw allow 443/tcp`，保留 SSH 规则。登录阿里云轻量应用服务器控制台 → 实例 → 防火墙，检查 TCP 80、443 入站，缺少时添加。不要对外放行 8080 或 OpenClaw 管理端口。[阿里云防火墙说明](https://help.aliyun.com/zh/simple-application-server/user-guide/manage-the-firewall-of-a-server)

在 Windows PowerShell 从公网验证。这里 `--resolve` 只影响当前命令，不修改 DNS。

```powershell
$serverIp = Read-Host '轻量应用服务器公网 IPv4'
curl.exe -fSI --resolve "chlors.cn:443:$serverIp" https://chlors.cn/
curl.exe -fSI --resolve "www.chlors.cn:443:$serverIp" https://www.chlors.cn/
```

### 3. Cloudflare DNS 及回滚

1. 若仍绑定 Pages，先备份根域和 www 记录。Cloudflare → DNS → 记录，移除对应 Pages CNAME。进入 Workers & Pages → chlors-s-home-page → 自定义域，移除这两个绑定。首次备案停站时可以提前做这一步。**保留 Pages 项目及 pages.dev 地址**，后台依赖它。[Cloudflare 自定义域说明](https://developers.cloudflare.com/pages/configuration/custom-domains/)
2. 仅在上述验收通过后创建两条 A 记录，名称为 `@` 和 `www`，值均为轻量服务器公网 IPv4，代理状态选「仅 DNS」。检查这两个名称没有指向旧站的独立 AAAA 或冲突记录。不要修改 NS、邮箱记录和 `status`。
3. 验证首页及备案链接、笔记、音乐拖动、在线状态和控制台登录。检查 HTTP 跳转 HTTPS。按要求在网站开通后 30 日内办理[公安联网备案](https://beian.mps.gov.cn/)，获批后按平台提供的代码展示标识。[阿里云说明](https://help.aliyun.com/zh/website/add-public-security-record-number-1)
4. **回滚**。正式版本更新失败时，将 `current` 原子切回上次记录的带备案号版本。首次切换失败时恢复原 DNS 和 Pages 自定义域绑定，确认 Pages 显示生效。只加 CNAME 不足以恢复。若仍处首次备案停站期，继续保持关闭。需要关闭阿里云公网入口时，取消本次新增的公网 Web 防火墙规则，执行 `sudo unlink /etc/nginx/sites-enabled/chlors-production`，再执行 `sudo nginx -t && sudo systemctl reload nginx`。本机预览和 SSH 仍保留。

```bash
cd /srv/chlors.cn
read -rp '上次正式版本号 ' previous
[[ "$previous" =~ ^[0-9]{8}-[0-9]{6}$ ]] &&
  grep -q 'https://beian.miit.gov.cn/' "releases/$previous/index.html" &&
  sudo ln -s "releases/$previous" "rollback-$previous" &&
  sudo mv -Tf "rollback-$previous" current
```

[原 Pages 环境变量与状态服务配置](CLOUDFLARE-DEPLOY.md) · [部署配置](deploy/aliyun/)
