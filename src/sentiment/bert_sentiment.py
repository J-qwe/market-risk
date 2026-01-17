# bert_sentiment_hf_mirror.py
"""
使用HF镜像源的BERT情感分析器 - 中文优化版
"""

import os
import sys
import logging
from typing import Dict, List, Any
import time

# 设置HF镜像源 - 这行很重要！
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

logger = logging.getLogger(__name__)

class HFMirrorSentimentAnalyzer:
    """使用HF镜像源的BERT中文情感分析器"""
    
    def __init__(self, use_small_model: bool = True):
        """
        初始化分析器
        
        Args:
            use_small_model: 是否使用小模型（推荐True，下载快）
        """
        print("🧠 正在初始化BERT中文情感分析器（使用镜像源）...")
        print(f"🎯 HF镜像源: {os.environ.get('HF_ENDPOINT', '默认')}")
        
        # 状态信息
        self.status = {
            "model_loaded": False,
            "model_name": None,
            "analyzed_count": 0,
            "mode": "initializing",
            "language": "chinese"  # 添加语言标记
        }
        
        # 中文关键词库（扩展版）
        self.risk_keywords = [
            "下跌", "暴跌", "亏损", "下滑", "下降", "预警", "风险", "违规",
            "调查", "诉讼", "处罚", "警告", "退市", "ST", "*ST", "问询",
            "监管", "爆雷", "债务", "违约", "破产", "重组", "裁员", "危机",
            "利空", "跌停", "破发", "破净", "减持", "质押", "冻结", "查封",
            "降价", "松动", "洗牌", "困境", "降价潮", "压力", "回调", "垃圾",
            "割肉", "被套", "跌停板", "一泻千里", "崩盘", "腰斩", "凉凉",
            "完蛋", "危险", "套牢", "割韭菜", "暴雷", "踩雷", "黑天鹅"
        ]
        
        self.positive_keywords = [
            "上涨", "大涨", "增长", "盈利", "利好", "突破", "创新", "新高",
            "合作", "签约", "中标", "扩产", "增产", "获奖", "表彰", "优秀",
            "领先", "升级", "转型", "复苏", "反弹", "回暖", "改善", "提升",
            "优化", "机会", "涨停", "翻倍", "增持", "回购", "分红", "送转",
            "业绩", "预增", "政策", "支持", "突破", "领先", "优秀", "升级",
            "牛市", "机会", "利好", "大涨", "上涨", "买点", "起来", "涨停",
            "上板", "发财", "空间", "利好", "机会", "突破", "领先", "优秀"
        ]
        
        # 中性词库（避免过度判断）
        self.neutral_keywords = [
            "平稳", "稳定", "持稳", "震荡", "盘整", "横盘", "观望", "中性",
            "关注", "观察", "分析", "研究", "报告", "公告", "公告", "通知",
            "披露", "公布", "发布", "召开", "会议", "交流", "调研", "访谈"
        ]
        
        # 尝试加载模型
        self._load_model(use_small_model)
        
        print(f"✅ BERT中文分析器初始化完成: {self.status}")
    
    def _load_model(self, use_small_model: bool):
        """加载BERT中文模型"""
        try:
            # 根据参数选择中文模型
            if use_small_model:
                # 方案A：轻量级中文情感分析模型
                model_name = "uer/roberta-base-finetuned-dianping-chinese"
                # 这是一个在大众点评中文评论上微调的RoBERTa模型，适合中文情感分析
                model_size = "~450MB"
            else:
                # 方案B：更准确的中文模型
                model_name = "hfl/chinese-bert-wwm-ext"
                # 或使用： "bert-base-chinese"
                model_size = "~420MB"
            
            print(f"📥 正在从镜像源下载中文模型: {model_name}")
            print(f"📦 预估大小: {model_size}，请耐心等待...")
            print("ℹ️  注意：这是中文专用模型，对中文文本分析更准确")
            
            # 导入transformers
            from transformers import AutoTokenizer, AutoModelForSequenceClassification
            import torch
            
            # 下载模型和tokenizer
            start_time = time.time()
            
            try:
                self.tokenizer = AutoTokenizer.from_pretrained(model_name)
                # 尝试加载情感分析分类模型，如果失败则加载基础模型
                try:
                    self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
                    model_type = "sentiment_classification"
                except:
                    # 如果是基础模型，需要自己添加分类头
                    print("⚠️  模型不是分类模型，加载基础版本...")
                    self.model = AutoModelForSequenceClassification.from_pretrained(
                        model_name, 
                        num_labels=3  # 风险/中性/正面 三类
                    )
                    model_type = "base_with_classifier"
                    
            except Exception as e:
                print(f"⚠️ 模型加载失败，使用备用方案: {e}")
                # 备用方案：使用通用的中文BERT
                model_name = "bert-base-chinese"
                self.tokenizer = AutoTokenizer.from_pretrained(model_name)
                self.model = AutoModelForSequenceClassification.from_pretrained(
                    model_name,
                    num_labels=3
                )
                model_type = "bert_base_chinese"
            
            # 设置为评估模式
            self.model.eval()
            
            download_time = time.time() - start_time
            print(f"🚀 中文模型下载完成！耗时: {download_time:.1f}秒")
            print(f"📚 模型类型: {model_type}")
            
            # 更新状态
            self.status.update({
                "model_loaded": True,
                "model_name": model_name,
                "mode": "chinese_bert",
                "download_time": f"{download_time:.1f}s",
                "model_type": model_type
            })
            
        except Exception as e:
            print(f"⚠️ 中文BERT模型加载失败: {e}")
            print("🔧 将使用中文关键词增强模式")
            self.status.update({
                "model_loaded": False,
                "model_name": None,
                "mode": "chinese_keyword_enhanced",
                "error": str(e)
            })
    
    def analyze(self, text: str, title: str = "") -> Dict[str, Any]:
        """
        分析中文文本情感
        
        Args:
            text: 文本内容
            title: 标题（可选）
        
        Returns:
            情感分析结果
        """
        if not text:
            return self._create_result(0, "中性", 0.5, "empty")
        
        try:
            # 中文处理：优先使用标题，标题通常包含关键信息
            if title:
                full_text = title  # 只使用标题进行分析
            else:
                full_text = text[:200]  # 限制文本长度
            
            # 如果是中文文本，进行预处理
            full_text = self._preprocess_chinese_text(full_text)
            
            if self.status["model_loaded"] and self.status.get("model_type") != "base_with_classifier":
                # 使用中文BERT模型分析
                bert_result = self._analyze_with_chinese_bert(full_text)
            else:
                # 使用中文关键词分析
                bert_result = self._analyze_chinese_keywords(full_text)
            
            # 中文关键词分析（总是执行）
            keyword_result = self._analyze_chinese_keywords(full_text)
            
            # 融合结果（调整权重，关键词更重要）
            final_result = self._fuse_chinese_results(bert_result, keyword_result)
            
            # 中文特殊处理：考虑文本长度和标点
            final_result = self._apply_chinese_heuristics(full_text, final_result)
            
            # 更新统计
            self.status["analyzed_count"] += 1
            
            return final_result
            
        except Exception as e:
            logger.error(f"中文分析失败: {e}")
            return self._create_result(0, "中性", 0.5, f"error: {str(e)}")
    
    def _preprocess_chinese_text(self, text: str) -> str:
        """预处理中文文本"""
        if not text:
            return ""
        
        # 简单清理
        text = text.strip()
        text = text.replace('\n', ' ').replace('\r', ' ')
        text = ' '.join(text.split())  # 去除多余空格
        
        # 截断过长的文本（BERT有长度限制）
        if len(text) > 500:
            text = text[:500]
        
        return text
    
    def _analyze_with_chinese_bert(self, text: str) -> Dict[str, Any]:
        """使用中文BERT模型分析"""
        try:
            import torch
            
            # 中文文本编码
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=128,  # 中文文本可以短一些
                padding=True
            )
            
            # 推理
            with torch.no_grad():
                outputs = self.model(**inputs)
                predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
            
            # 获取概率
            probs = predictions[0].numpy()
            
            # 根据模型输出维度处理
            if len(probs) >= 3:
                # 假设是三类：[负面, 中性, 正面]
                negative_prob = probs[0]
                neutral_prob = probs[1]
                positive_prob = probs[2]
                
                # 计算情感分数（-1到1）
                bert_score = positive_prob - negative_prob
                confidence = max(negative_prob, neutral_prob, positive_prob)
                
                # 中文情感标签
                if bert_score < -0.3:
                    label = "风险"
                elif bert_score > 0.3:
                    label = "正面"
                else:
                    label = "中性"
                    
            elif len(probs) >= 2:
                # 二分类模型
                prob_0 = probs[0]
                prob_1 = probs[1]
                
                # 假设第一个是负面，第二个是正面
                bert_score = prob_1 - prob_0
                confidence = max(prob_0, prob_1)
                
                if bert_score < -0.3:
                    label = "风险"
                elif bert_score > 0.3:
                    label = "正面"
                else:
                    label = "中性"
            else:
                bert_score = 0
                label = "中性"
                confidence = 0.5
            
            return {
                "score": float(bert_score),
                "label": label,
                "confidence": float(confidence),
                "method": "chinese_bert",
                "probabilities": probs.tolist()
            }
            
        except Exception as e:
            logger.error(f"中文BERT分析失败: {e}")
            # 回退到关键词分析
            return self._analyze_chinese_keywords(text)
    
    def _analyze_chinese_keywords(self, text: str) -> Dict[str, Any]:
        """使用中文关键词分析"""
        text_lower = text
        
        # 统计中文关键词
        risk_count = sum(1 for word in self.risk_keywords if word in text_lower)
        positive_count = sum(1 for word in self.positive_keywords if word in text_lower)
        neutral_count = sum(1 for word in self.neutral_keywords if word in text_lower)
        
        total = risk_count + positive_count
        
        if total > 0:
            # 计算分数（风险词的权重更高）
            score = (positive_count - risk_count * 1.5) / total
            score = max(-1.0, min(1.0, score))
            
            # 如果有中性词，降低情感强度
            if neutral_count > 0:
                score *= 0.7
            
            if score < -0.4:  # 中文判断更严格
                label = "风险"
            elif score > 0.4:
                label = "正面"
            else:
                label = "中性"
            
            # 置信度计算
            confidence = 0.6 + min(total * 0.05, 0.3)  # 降低关键词权重
        else:
            # 没有关键词，默认为中性
            score = 0
            label = "中性"
            confidence = 0.5
        
        return {
            "score": score,
            "label": label,
            "confidence": confidence,
            "method": "chinese_keyword",
            "risk_count": risk_count,
            "positive_count": positive_count,
            "neutral_count": neutral_count
        }
    
    def _fuse_chinese_results(self, bert_result: Dict, keyword_result: Dict) -> Dict[str, Any]:
        """融合中文BERT和关键词结果"""
        bert_score = bert_result.get("score", 0)
        bert_conf = bert_result.get("confidence", 0.5)
        bert_label = bert_result.get("label", "中性")
        
        keyword_score = keyword_result.get("score", 0)
        keyword_conf = keyword_result.get("confidence", 0.5)
        keyword_label = keyword_result.get("label", "中性")
        
        # 中文处理：关键词更重要
        if keyword_result.get("risk_count", 0) > 0 or keyword_result.get("positive_count", 0) > 0:
            # 关键词权重60%，BERT权重40%（中文关键词更可靠）
            final_score = keyword_score * 0.6 + bert_score * 0.4
            final_conf = keyword_conf * 0.6 + bert_conf * 0.4
            
            # 优先使用关键词判断
            if keyword_result.get("risk_count", 0) >= 2:  # 有多个风险词
                final_label = "风险"
                final_score = max(-0.8, final_score - 0.2)
            elif keyword_result.get("positive_count", 0) >= 2:
                final_label = "正面"
                final_score = min(0.8, final_score + 0.2)
            elif bert_label != keyword_label:
                # 不一致时，降低置信度，倾向于中性
                final_conf *= 0.7
                if abs(bert_score) < 0.3 and abs(keyword_score) < 0.3:
                    final_label = "中性"
                else:
                    final_label = keyword_label  # 优先关键词
            else:
                final_label = bert_label
        else:
            # 没有关键词，使用BERT结果，但保守一点
            final_score = bert_score * 0.8  # 降低强度
            final_conf = bert_conf * 0.8
            final_label = bert_label
        
        # 确保分数在合理范围
        final_score = max(-1.0, min(1.0, final_score))
        
        return self._create_result(
            final_score,
            final_label,
            final_conf,
            f"chinese_{bert_result.get('method', 'unknown')}+{keyword_result.get('method', 'unknown')}"
        )
    
    def _apply_chinese_heuristics(self, text: str, result: Dict) -> Dict:
        """应用中文启发式规则"""
        score = result["sentiment_score"]
        label = result["sentiment_label"]
        confidence = result["confidence"]
        
        # 规则1：短文本倾向于中性
        if len(text) < 10:
            score = score * 0.5
            label = "中性" if abs(score) < 0.3 else label
        
        # 规则2：包含疑问句倾向于中性
        if "？" in text or "?" in text or "吗" in text or "如何" in text:
            score = score * 0.7
            confidence = confidence * 0.9
        
        # 规则3：避免极端判断
        if abs(score) > 0.8:
            score = score * 0.8
            confidence = confidence * 0.9
        
        result["sentiment_score"] = round(score, 3)
        result["sentiment_label"] = label
        result["confidence"] = round(confidence, 3)
        
        return result
    
    def _create_result(self, score: float, label: str, confidence: float, method: str) -> Dict[str, Any]:
        """创建标准化结果"""
        return {
            "success": True,
            "sentiment_score": round(score, 3),
            "sentiment_label": label,
            "confidence": round(confidence, 3),
            "method": method,
            "model_mode": self.status["mode"],
            "language": "chinese",
            "timestamp": time.time()
        }
    
    def analyze_batch(self, texts: List[str]) -> List[Dict[str, Any]]:
        """批量分析"""
        return [self.analyze(text) for text in texts]
    
    def get_status(self) -> Dict[str, Any]:
        """获取状态"""
        return self.status.copy()


# 全局实例 - 使用小模型（推荐）
sentiment_analyzer = HFMirrorSentimentAnalyzer(use_small_model=True)