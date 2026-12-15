# 3Dprint DIY · 照片转手办

`figurine-print` 是一个 Codex 技能，用来把参考照片或插画制作成全彩 3D 打印手办。先参考八种造型选款，每个角色单独出三视图，确认造型后在 Blender 前台分步建模，最终交付独立的打印压缩包。

[下载技能包](./figurine-print.zip) · [查看技能定义](./figurine-print/SKILL.md) · [前台建模](./figurine-print/references/live.md) · [导出与验收](./figurine-print/references/print.md)

## 先选造型

**八款预览 · 简化发纹版**

同样的两位女生，左边是蓝衣长黑发，右边是黑衣棕发、戴圆框眼镜。01 和 07 是动物与幻想生物，其余六款保留人物脸。点击图片可看大图。下图是 3D 造型效果图，实物细节取决于打印尺寸和工艺。

01、03、05 保留原版造型和神态，头发用光滑的大块面表现，只留主要分缝。02、04、06、07、08 用大块发型、简洁配色和晕染腮红，方便小尺寸打印。选款时可以留意眼神和嘴角，比如 06 的蓝衣女生好奇地探头，黑衣女生闭眼笑，到了 08 则换成蓝衣女生笑弯了眼。

| 01 萌宠趴趴 | 02 大头小像 |
| :---: | :---: |
| ![萌宠趴趴](https://raw.githubusercontent.com/13392903419/3Dprint_DIY/main/figurine-print/assets/styles/01-paws.jpg?v=23bbadb8f9) | ![大头小像](https://raw.githubusercontent.com/13392903419/3Dprint_DIY/main/figurine-print/assets/styles/02-portrait.jpg?v=90ea9ac068) |
| 趴姿小动物，前爪托腮 | 只做头部，保留刘海与眼镜，可加头套 |

| 03 头套团子 | 04 全身萌偶 |
| :---: | :---: |
| ![头套团子](https://raw.githubusercontent.com/13392903419/3Dprint_DIY/main/figurine-print/assets/styles/03-hood.jpg?v=288b0c3125) | ![全身萌偶](https://raw.githubusercontent.com/13392903419/3Dprint_DIY/main/figurine-print/assets/styles/04-chibi.jpg?v=8c14d8a1c3) |
| 动物头套包住脸颊，圆身小脚 | 保留发型、穿搭、随身物件和动作 |

| 05 兔帽奶团 | 06 手机趴趴 |
| :---: | :---: |
| ![兔帽奶团](https://raw.githubusercontent.com/13392903419/3Dprint_DIY/main/figurine-print/assets/styles/05-bunny.jpg?v=137adee277) | ![手机趴趴](https://raw.githubusercontent.com/13392903419/3Dprint_DIY/main/figurine-print/assets/styles/06-phone.jpg?v=383abeb3ab) |
| 兔耳软帽配连体衣，露出刘海和人耳 | 人脸趴姿，双手搭在手机边沿 |

| 07 幻梦精灵 | 08 软糖坐坐 |
| :---: | :---: |
| ![幻梦精灵](https://raw.githubusercontent.com/13392903419/3Dprint_DIY/main/figurine-print/assets/styles/07-sprites.jpg?v=ced9ba3924) | ![软糖坐坐](https://raw.githubusercontent.com/13392903419/3Dprint_DIY/main/figurine-print/assets/styles/08-seated.jpg?v=b10ba3fbca) |
| 用小动物或幻想生物表现人物特征 | 双腿朝前的固定坐姿，露出脚底肉垫 |

[查看各款细节和打印建议](./figurine-print/references/styles.md)

解压技能包后，用浏览器打开 `figurine-print/assets/styles/index.html` 即可离线选款、放大图片、编辑并复制请求。把请求和照片发给 Codex 即可继续。也可直接在对话中回复编号，例如“左边选 01，右边选 03”。已经指定造型或有确认稿时会跳过选款。

## 安装与使用

需要支持本地技能和图像生成的 Codex 环境，以及能打开图形窗口的 Blender。脚本已在 macOS 和 Blender 5.3.1 上测试。

1. 下载并解压 `figurine-print.zip`，或直接复制仓库中的 `figurine-print` 文件夹。
2. 将整个文件夹放入 `~/.codex/skills/`。若设置过 `CODEX_HOME`，则放入该目录的 `skills/` 下。确认文件路径为 `skills/figurine-print/SKILL.md`。
3. 在 Codex 新会话中上传参考图，并输入以下示例请求。

> 用 $figurine-print 先给我看八款参考图。我选定后，把照片里的两个人分别做成 35 mm 高的手办。先给我看每个人的正面、侧面、背面，等我确认后在 Blender 前台建模，最后分别导出全彩打印包。

## 工作流程

| 阶段 | 结果 |
| --- | --- |
| 选款 | 按编号、名字或自定义需求选择手办风格 |
| 确认造型 | 每人一张正、侧、背三视图，可按反馈调整 |
| 前台建模 | 在独立窗口逐步创建实际几何体，保存可编辑的 .blend 工程 |
| 打印准备 | 根据目标高度处理连接强度、网格合并、减面、UV 和颜色烘焙 |
| 回读检查 | 从候选 ZIP 重新导入，检查尺寸、网格、纹理和薄区，输出三视图与检查报告 |

建模脚本需要根据确认稿定制。仓库内的 [冬装范例](./figurine-print/scripts/winter_example.py) 提供两种造型供改编。细发丝、眼镜、悬空配件等可能需要单独加固或转换为贴图细节。

**本仓库的 ZIP 用于安装技能。** 运行技能后生成的打印 ZIP 才用于提交给打印服务，每个打印包只含同名的 OBJ、MTL 和 RGB PNG。请核对平台预览中的毫米尺寸和颜色。壁厚抽检不能替代打印服务商审核或实物试印。
