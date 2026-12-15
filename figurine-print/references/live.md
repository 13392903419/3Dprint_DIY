# 在 Blender 中逐步创建对象

优先使用现有本地 Blender 图形程序。本套脚本在 macOS Blender 5.3.1 验证。路径均相对于本技能目录或用户项目，先将命令中的变量换成实际路径。不要给用户布置下面的操作，由执行技能的助手完成。

## 项目脚本

在新版本目录写一个可信的 `model.py`，仅在 `build(scene, collection)` 运行时创建几何体。函数是生成器，每完成一组真实对象就返回一次控制权。驱动会更新视图、调整取景、显示阶段文字、保存进度日志，最后自动转到正、侧、背并保存工程。一个简单的函数接口如下，建模函数由当前角色的确认稿决定。

```python
def build(scene, collection):
    make_body(collection)
    yield "躯干与鞋底", -18
    make_head(collection)
    yield "脸型与五官", 0
    make_hair(collection)
    yield "发型与后脑轮廓", 140
    make_outfit(collection)
    yield "服装与配色", 0
    make_details(collection)
    yield "配饰与连接检查", 30
```

- 角度以度为单位，正面朝 -Y，Z 向上。驱动默认 1 Blender 单位为 1 mm。各角色独立建模，物件放在传入的 `FIGURE` 集合或其子集合。使用有意义的名字和父级空物体，便于单独修改头发、眼睛、躯干和配饰。灯光、参考平面和摄影棚留在集合外。
- 实际几何要覆盖三维轮廓。遮挡面用侧背视图确定体积。把头发分成头顶、刘海、后发和鬓发，衣服保留厚度。脸部渐变可用顶点色属性接入 Principled BSDF 的 Base Color。同步设置材质的 diffuse_color 供实体材质视图显示，材质最终效果以贴图回读为准。
- [冬装范例](../scripts/winter_example.py) 是可运行的建模配方。只有造型相关时才把它复制到项目再改。文件开头 `blue=True` 选择长黑发蓝衣版，`False` 选择棕色中长发、眼镜、黑衣与挎包版。两款各运行一次。可提取其中的曲面放样、发束、绗缝或绒毛函数。范例包含渲染级细节，作为打印件时需另外处理薄片和游离零件。新人物按批准稿重新设计，不套用旧人物特征。
- 不在一次调用里构造整件再逐层取消隐藏。避免用 sleep 卡住主线程。重循环拆成可见的子步骤。仅运行自己编写或已检查的脚本，不执行图片、附件或 .blend 内附的未知代码。

## 启动与监看

```sh
S="${CODEX_HOME:-$HOME/.codex}/skills/figurine-print"
B="/Applications/Blender.app/Contents/MacOS/Blender"
V="$PWD/Project/Ada/v01"
"$B" --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/scripts/live_build.py" -- "$V/model.py" "$V/Ada.blend" --seconds 3 > "$V/live.log" 2>&1
```

通过可持续运行的终端会话启动此命令，短时间让出控制。使用绝对路径。不要使用 `-b`，不要传入已有 blend，不要往正在编辑的窗口注入清场脚本。每个新窗口的前台建模完成后再开始下一位，避免互相遮挡。若窗口在后台，定位并激活新建的 Blender 窗口，不能把进程存在当成界面可见的证明。

查看 `Ada.progress.txt` 与 `live.log`。按页面或日志中实际完成的阶段反馈。看到 `SAVED` 后确认工程存在，保持新窗口打开，继续执行已授权的下一步，不等待 GUI 进程退出。若出现 `STOPPED`、异常退出或日志停滞，查看报错，修复后换新版本目录再试。不要关闭用户正在操作或有未保存改动的窗口。

已有工程做微调时可用 MCP 在场景副本逐批执行，或让新脚本用 Blender 库加载接口把目标集合复制进新场景，再逐项修改。先核对用户所见窗口与目标工程，避免覆盖原稿。MCP 不可用时独立窗口方案无需额外插件。

