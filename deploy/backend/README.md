# 公网副本部署

## 服务登记

| 项目 | 配置 |
| --- | --- |
| 页面名称 | 科研与产品方向 |
| 公网入口 | https://transagent.sutpc.com/subapp/research-workshop/ |
| GitHub Pages | https://magicrelic.github.io/research-workshop/ |
| 源码 | https://github.com/magicrelic/research-workshop |
| SSH 主机 | `backend`，内网地址 `10.10.180.26` |
| 静态服务 | `research-workshop-web`，监听 `127.0.0.1:18002` |
| 公网链路 | HTTPS 入口 → 既有网关 `8013` → 本机静态服务 `18002` |
| 内网网关 | `http://10.10.180.26:18013/subapp/research-workshop/` |
| 部署目录 | `/lvmdata/transagent/research-workshop` |
| 生效版本 | 部署目录下 `current` 符号链接 |
| 版本记录 | `releases/<release>/release.json`，含源提交、Pages 运行编号和文件校验值 |
| 全局服务台账 | `/home/harddisk/hufq/backend/backend-web.md` |

网关去除 `/subapp/research-workshop/` 前缀后转发；不带末尾斜杠的地址返回 308。新增路由只使用既有 HTTPS 入口，不新增公网端口。

## 发布

默认只更新公网backend，使用本地构建产物，不推送GitHub、不触发Pages。

公网更新采用快速发布：只核对本次修改的内容、构建产物、实际入口及网关健康，不常规进行全站验收或手机版检查。手机版检查仅在用户明确要求时开展；GitHub Pages仅在用户明确要求同步时发布。

当前工作机需具备Python 3.12或更新版本、`rsync`和可用的`ssh backend`。在站点源码目录构建并发布：

```sh
python3 scripts/build.py
python3 scripts/deploy_backend.py --public-dir public
```

只更新技术子页面时使用：

```sh
python3 scripts/deploy_backend.py --public-dir public --technology-only
```

`--technology-only`要求主站所有文件与当前线上版本逐字节一致。`--expected-release <版本目录名>`可指定本次修改依据的线上版本，防止覆盖后续发布。发布前校验文件白名单、内容版本与资源哈希；记录本地产物来源和内容摘要，并通过原子切换生效。容器配置相同时保持原容器运行。

只有用户明确要求同步GitHub Pages时，才提交推送并等待Pages工作流成功。需要将该已发布产物同步到公网时，可显式指定：

```sh
python3 scripts/deploy_backend.py --run-id <成功的Pages运行编号>
```

只分发静态网页产物，不复制整个项目、内部文档、原始资料、账号或密钥。

配置文件：

- [compose.yaml](compose.yaml)：静态容器、只读挂载、健康检查及日志轮转。
- [nginx.conf](nginx.conf)：本机监听、静态文件、预压缩和缓存。
- [gateway-location.conf](gateway-location.conf)：既有网关中的本项目路由。
- [部署命令](../../scripts/deploy_backend.py)：产物校验、版本切换和网关配置检查。

公网网关配置位于 `/lvmdata/transagent/embodied-intelligence/releases/20260908t112602/deploy/backend/gateway-nginx.conf`。修改前校验其内容，保留原文件备份，只增改带有 `research-workshop:begin` 与 `research-workshop:end` 标记的区段；通过 `nginx -t` 后平滑重载。

## 验证

公开首页和子路径健康检查均须返回 200；无斜杠入口须返回 308：

```sh
curl -I https://transagent.sutpc.com/subapp/research-workshop/
curl -I https://transagent.sutpc.com/subapp/research-workshop
curl https://transagent.sutpc.com/subapp/research-workshop/healthz
```

按本次变更范围核对实际页面与必要资源是否与本地产物一致，并检查相关交互及既有网关健康；不扩大为全站检查或手机版检查。明确同步Pages时，再比较两站版本。

HTML 和迁移入口要求重新验证缓存，`assets/version.json` 不缓存；含内容哈希的资源可长期缓存。静态文本预生成 gzip，保留原文件与 MIME 类型。不存在的资源返回 404，不用首页冒充缺失脚本。

## 回滚

版本目录保留发布产物及校验记录。内容回滚仅切换本项目的 `current`，不覆盖共享网关配置：

```sh
ssh backend
cd /lvmdata/transagent/research-workshop
readlink current
ls releases
workshop_release='<已验证的版本目录名>'
test -f "releases/$workshop_release/public/index.html"
ln -s "releases/$workshop_release" current.rollback
mv -Tf current.rollback current
curl --fail http://127.0.0.1:18002/healthz
```

核对公网首页及该版本资源后，在服务台账登记回滚版本与验证结果。若两站均需回滚，通过 Git 提交回退、重新发布 Pages，再同步同一构建产物。撤销公网路由时只移除本项目标记区段，避免覆盖其他子应用的后续配置。
