# 3Dprint DIY · 照片转手办

`figurine-print` 是一个 Codex 技能，用来把参考照片或插画制作成全彩 3D 打印手办。每个角色单独出三视图，确认造型后在 Blender 前台分步建模，最终交付独立的打印压缩包。

[下载技能包](./figurine-print.zip) · [查看技能定义](./figurine-print/SKILL.md) · [前台建模](./figurine-print/references/live.md) · [导出与验收](./figurine-print/references/print.md)

## 安装与使用

需要支持本地技能和图像生成的 Codex 环境，以及能打开图形窗口的 Blender。脚本已在 macOS 和 Blender 5.3.1 上测试。

1. 下载并解压 `figurine-print.zip`，或直接复制仓库中的 `figurine-print` 文件夹。
2. 将整个文件夹放入 `~/.codex/skills/`。若设置过 `CODEX_HOME`，则放入该目录的 `skills/` 下。确认文件路径为 `skills/figurine-print/SKILL.md`。
3. 在 Codex 新会话中上传参考图，并输入以下示例请求。

> 用 $figurine-print 把照片里的两个人分别做成 Q 版手办。头和身体的高度比为 1:1，总高各 35 mm。先给我看每个人的正面、侧面、背面，等我确认后在 Blender 前台建模，最后分别导出全彩打印包。

## 工作流程

| 阶段 | 结果 |
| --- | --- |
| 确认造型 | 每人一张正、侧、背三视图，可按反馈调整 |
| 前台建模 | 在独立窗口逐步创建实际几何体，保存可编辑的 .blend 工程 |
| 打印准备 | 根据目标高度处理连接强度、网格合并、减面、UV 和颜色烘焙 |
| 回读检查 | 从候选 ZIP 重新导入，检查尺寸、网格、纹理和薄区，输出三视图与检查报告 |

建模脚本需要根据确认稿定制。仓库内的 [冬装范例](./figurine-print/scripts/winter_example.py) 提供两种造型供改编。细发丝、眼镜、悬空配件等可能需要单独加固或转换为贴图细节。

**本仓库的 ZIP 用于安装技能。** 运行技能后生成的打印 ZIP 才用于提交给打印服务，每个打印包只含同名的 OBJ、MTL 和 RGB PNG。请核对平台预览中的毫米尺寸和颜色。壁厚抽检不能替代打印服务商审核或实物试印。
