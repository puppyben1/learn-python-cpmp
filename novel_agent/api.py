"""
小说生成 Agent - FastAPI 实现
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import uuid
import json
import os

app = FastAPI(title="小说生成Agent")

# ============== 数据模型 ==============

class NovelOutline(BaseModel):
    """小说大纲"""
    title: str
    genre: str  # 都市、玄幻、科幻、言情等
    synopsis: str  # 故事概要
    characters: List[dict]  # 人物表
    setting: str  # 故事背景


class ChapterContent(BaseModel):
    """章节内容"""
    chapter_id: int
    title: str
    content: str
    word_count: int


class CreateNovelRequest(BaseModel):
    """创建小说请求"""
    genre: str = Field(..., description="小说题材")
    theme: str = Field(..., description="小说主题/关键词")
    style: Optional[str] = Field("通俗易懂", description="文风要求")


class GenerateChapterRequest(BaseModel):
    """生成章节请求"""
    novel_id: str = Field(..., description="小说ID")
    chapter_title: Optional[str] = Field(None, description="指定章节标题")
    plot_hint: Optional[str] = Field(None, description="剧情提示")


class NovelProject(BaseModel):
    """完整的小说项目"""
    id: str
    outline: NovelOutline
    chapters: List[ChapterContent]
    created_at: str
    updated_at: str
    status: str  # outline_created, writing, completed

# ============== 存储层 ==============

class NovelStorage:
    """本地JSON存储"""
    
    def __init__(self, storage_path: str = "./novels_data"):
        self.storage_path = storage_path
        os.makedirs(storage_path, exist_ok=True)
    
    def _get_file_path(self, novel_id: str) -> str:
        return os.path.join(self.storage_path, f"{novel_id}.json")
    
    def save(self, novel: NovelProject) -> bool:
        try:
            with open(self._get_file_path(novel.id), "w", encoding="utf-8") as f:
                json.dump(novel.model_dump(), f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存失败: {e}")
            return False
    
    def load(self, novel_id: str) -> Optional[NovelProject]:
        try:
            with open(self._get_file_path(novel_id), "r", encoding="utf-8") as f:
                data = json.load(f)
            return NovelProject(**data)
        except Exception:
            return None
    
    def list_all(self) -> List[dict]:
        novels = []
        for filename in os.listdir(self.storage_path):
            if filename.endswith(".json"):
                novel_id = filename.replace(".json", "")
                novel = self.load(novel_id)
                if novel:
                    novels.append({
                        "id": novel.id,
                        "title": novel.outline.title,
                        "genre": novel.outline.genre,
                        "chapter_count": len(novel.chapters),
                        "status": novel.status,
                        "created_at": novel.created_at
                    })
        return novels

storage = NovelStorage()

# ============== Agent 核心逻辑 ==============

class NovelAgent:
    """小说生成Agent核心"""
    
    SYSTEM_PROMPT = """你是一位专业的小说创作大师。以下是你的创作准则：

## 创作原则
1. 深入理解用户需求，构建引人入胜的剧情
2. 人物刻画立体，对话自然流畅
3. 场景描写生动，细节丰富
4. 情节推进节奏适当，张弛有度

## 输出严格格式
生成内容必须包含以下部分：

### 故事概要（200字内）
- 核心冲突
- 主线剧情
- 结局走向

### 人物设定表
| 角色名 | 性格 | 背景 | 关键特征 |
|--------|------|------|----------|
| xxx | xxx | xxx | xxx |

### 章节正文
- 清晰的场景转换
- 生动的对话
- 合理的心理描写
- 适当的伏笔铺垫

## 质量要求
- 禁止生成任何违规内容
- 文字优美流畅
- 逻辑自洽合理"""

    def __init__(self):
        self.conversation_history: dict = {}  # 按novel_id存储对话历史
    
    def generate_outline(self, genre: str, theme: str, style: str = "通俗易懂") -> dict:
        """生成小说大纲"""
        prompt = f"""
## 任务
请为一部{genre}题材小说创作大纲。

## 题材与主题
- 题材：{genre}
- 主题关键词：{theme}
- 文风要求：{style}

## 要求
1. 创作一个引人入胜的故事概要
2. 设计3-5个主要人物
3. 规划故事背景和世界观
4. 拟定10-15章的故事主线

请严格按照以下JSON格式输出：
{{
    "title": "小说标题",
    "genre": "{genre}",
    "synopsis": "故事概要",
    "characters": [
        {{"name": "角色名", "personality": "性格", "background": "背景", "key_features": "关键特征"}}
    ],
    "setting": "故事背景设定",
    "chapter_plan": ["第1章标题", "第2章标题", ...]
}}
"""
        # 实际项目中这里会调用LLM API
        # 这里返回模拟数据作为示例
        return self._mock_generate_outline(genre, theme)
    
    def _mock_generate_outline(self, genre: str, theme: str) -> dict:
        """模拟大纲生成"""
        return {
            "title": f"《{theme}的奇幻之旅》",
            "genre": genre,
            "synopsis": f"一个关于{theme}的动人故事...",
            "characters": [
                {
                    "name": "主角",
                    "personality": "勇敢、善良、有些鲁莽",
                    "background": "普通家庭出身的大学生",
                    "key_features": "拥有特殊能力"
                }
            ],
            "setting": "现代都市与异世界交织",
            "chapter_plan": ["相遇", "觉醒", "冒险", "成长", "决战"]
        }
    
    def generate_chapter(self, novel_id: str, chapter_num: int, 
                        outline: dict, previous_chapters: List[str],
                        chapter_title: str = None, plot_hint: str = None) -> dict:
        """生成章节内容"""
        # 构建上下文
        context = f"""
## 小说信息
标题：{outline['title']}
题材：{outline['genre']}
背景设定：{outline['setting']}

## 主要人物
{json.dumps(outline['characters'], ensure_ascii=False, indent=2)}

## 已有章节摘要
"""
        for i, summary in enumerate(previous_chapters, 1):
            context += f"第{i}章：{summary}\n"
        
        context += f"""
## 当前任务
请生成第{chapter_num}章内容。
"""
        if chapter_title:
            context += f"章节标题：《{chapter_title}》\n"
        if plot_hint:
            context += f"剧情提示：{plot_hint}\n"
        
        context += """
## 输出格式
请输出JSON格式：
{
    "chapter_id": 章节序号,
    "title": "章节标题",
    "content": "章节正文（500-1500字）",
    "word_count": 字数
}
"""
        # 实际项目中这里会调用LLM API
        return {
            "chapter_id": chapter_num,
            "title": chapter_title or f"第{chapter_num}章",
            "content": f"这里是第{chapter_num}章的正文内容...",
            "word_count": 1200
        }


agent = NovelAgent()

# ============== API 路由 ==============

@app.post("/api/novels", response_model=dict)
async def create_novel(request: CreateNovelRequest):
    """创建新小说项目，生成大纲"""
    novel_id = str(uuid.uuid4())[:8]
    
    # 生成大纲
    outline_data = agent.generate_outline(request.genre, request.theme, request.style)
    
    # 构建项目
    novel = NovelProject(
        id=novel_id,
        outline=NovelOutline(**outline_data),
        chapters=[],
        created_at=datetime.now().isoformat(),
        updated_at=datetime.now().isoformat(),
        status="outline_created"
    )
    
    # 保存
    storage.save(novel)
    
    return {
        "novel_id": novel_id,
        "outline": outline_data,
        "message": "小说大纲已生成并保存"
    }


@app.get("/api/novels")
async def list_novels():
    """列出所有小说"""
    return {"novels": storage.list_all()}


@app.get("/api/novels/{novel_id}")
async def get_novel(novel_id: str):
    """获取小说详情"""
    novel = storage.load(novel_id)
    if not novel:
        raise HTTPException(status_code=404, detail="小说不存在")
    return novel


@app.post("/api/novels/{novel_id}/chapters")
async def generate_chapter(novel_id: str, request: GenerateChapterRequest):
    """生成新章节"""
    novel = storage.load(novel_id)
    if not novel:
        raise HTTPException(status_code=404, detail="小说不存在")
    
    # 计算章节序号
    next_chapter_num = len(novel.chapters) + 1
    
    # 生成章节
    previous_summaries = [ch.title for ch in novel.chapters]
    chapter_data = agent.generate_chapter(
        novel_id=novel_id,
        chapter_num=next_chapter_num,
        outline=novel.outline.model_dump(),
        previous_chapters=previous_summaries,
        chapter_title=request.chapter_title,
        plot_hint=request.plot_hint
    )
    
    # 保存章节
    novel.chapters.append(ChapterContent(**chapter_data))
    novel.updated_at = datetime.now().isoformat()
    novel.status = "writing"
    storage.save(novel)
    
    return {
        "chapter": chapter_data,
        "message": f"第{next_chapter_num}章已生成并保存"
    }


@app.get("/api/novels/{novel_id}/export")
async def export_novel(novel_id: str):
    """导出完整小说为文本"""
    novel = storage.load(novel_id)
    if not novel:
        raise HTTPException(status_code=404, detail="小说不存在")
    
    # 组装完整文本
    full_text = f"# {novel.outline.title}\n\n"
    full_text += f"## 故事概要\n{novel.outline.synopsis}\n\n"
    full_text += f"## 人物设定\n"
    for char in novel.outline.characters:
        full_text += f"- {char['name']}：{char['personality']}，{char['background']}\n"
    full_text += "\n"
    full_text += f"## 正文\n\n"
    
    for chapter in novel.chapters:
        full_text += f"### {chapter.title}\n\n{chapter.content}\n\n"
    
    return {"content": full_text, "novel_id": novel_id}
