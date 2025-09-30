import requests
import json
from typing import Dict, List, Optional
import time
from utils.prompts import (
    TASK_GENERATION_SYSTEM_PROMPT,  # 新版本 system prompt
    TASK_GENERATION_USER_PROMPT,    # 新版本 user prompt
    CHARACTER_CONSISTENCY_PROMPT, 
    BATTLE_STORY_PROMPT, 
    PORTRAIT_GENERATION_PROMPT,
    AWAKENED_CHARACTER_PROMPT
)

class AIService:
    """AI服务接口类，负责与OpenRouter API交互"""
    
    def __init__(self, api_key: str, base_url: str = "https://openrouter.ai/api/v1"):
        self.api_key = api_key
        self.base_url = base_url
        # 优先使用免费模型，如果需要可以修改为付费模型
        self.default_model = "deepseek/deepseek-chat-v3.1:free"
        self.max_retries = 3
        self.timeout = 30
        
    def _make_request(self, prompt: str = None, system_prompt: str = None, user_prompt: str = None, 
                     model: str = None, temperature: float = 0.7, max_tokens: int = 2000) -> str:
        """发送API请求。支持两种模式：
        1. 旧模式：传入 prompt 参数
        2. 新模式：传入 system_prompt 和 user_prompt 参数
        """
        if not self.api_key:
            raise ValueError("API密钥未设置")
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:5000",
            "X-Title": "AI Fantasy Adventure Game"
        }
        
        # 构建消息列表
        if system_prompt and user_prompt:
            # 新模式：system + user 分离
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
        elif prompt:
            # 旧模式：单一 user 消息
            messages = [{"role": "user", "content": prompt}]
        else:
            raise ValueError("必须提供 prompt 或 system_prompt+user_prompt")
        
        data = {
            "model": model or self.default_model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        for attempt in range(self.max_retries):
            try:
                response = requests.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=data,
                    timeout=self.timeout
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return result["choices"][0]["message"]["content"]
                elif response.status_code == 429:
                    # 处理速率限制
                    wait_time = 2 ** attempt
                    print(f"API速率限制，等待{wait_time}秒后重试...")
                    time.sleep(wait_time)
                    continue
                else:
                    error_msg = f"API调用失败: {response.status_code} - {response.text}"
                    print(error_msg)
                    if attempt == self.max_retries - 1:
                        raise Exception(error_msg)
                    
            except requests.exceptions.Timeout:
                print(f"请求超时，第{attempt + 1}次重试...")
                if attempt == self.max_retries - 1:
                    raise Exception("API请求超时")
            except requests.exceptions.RequestException as e:
                print(f"网络请求失败: {str(e)}")
                if attempt == self.max_retries - 1:
                    raise Exception(f"网络请求失败: {str(e)}")
                
        raise Exception("API调用失败：超过最大重试次数")
    
    def generate_task(self, character_name: str, character_background: str, chat_history: List[Dict], current_stage: int) -> Dict:
        """生成冒险任务
        
        Args:
            character_name: 角色名称
            character_background: 角色背景
            chat_history: 对话历史
            current_stage: 当前关卡
        """
        print(f"🔴 [调试] 开始生成任务 - 关卡: {current_stage}")
        print(f"🔴 [调试] 角色背景: {character_background[:100]}...")
        print(f"🔴 [调试] AIService实例API密钥状态: {'***已设置***' if self.api_key else '未设置'}")
        print(f"🔴 [调试] API密钥长度: {len(self.api_key) if self.api_key else 0}")
        print(f"🔴 [调试] API密钥前10位: {self.api_key[:10] if self.api_key else '无'}")
        
        try:
            # 检查API密钥
            if not self.api_key or len(self.api_key.strip()) == 0:
                print("⚠️  [调试] API密钥未设置或为空，使用默认任务")
                return self._get_default_task(current_stage)
            
            # 构建prompt
            history_str = json.dumps(chat_history, ensure_ascii=False) if chat_history else "[]"
            
            # 使用 system + user 分离模式
            system_prompt = TASK_GENERATION_SYSTEM_PROMPT
            user_prompt = TASK_GENERATION_USER_PROMPT.format(
                character_name=character_name,
                character_background=character_background,
                current_stage=current_stage,
                chat_history=history_str
            )
            
            print(f"🚀 [调试] 发送AI请求...")
            print(f"🔴 [调试] System Prompt长度: {len(system_prompt)}")
            print(f"🔴 [调试] User Prompt长度: {len(user_prompt)}")
            response = self._make_request(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=0.8
            )
            print(f"✅ [调试] AI响应成功，长度: {len(response)}")
            
            # 解析JSON响应（增强重试机制）
            max_retry_attempts = 3
            for retry_attempt in range(max_retry_attempts):
                try:
                    print(f"🔄 [重试{retry_attempt + 1}] 开始JSON解析")
                    print(f"🔴 [调试] 原始AI响应: {response[:500]}...")
                    
                    # 尝试从响应中提取JSON
                    json_str = self._extract_json_from_response(response)
                    print(f"📝 [提取] JSON字符串: {json_str[:300]}...")
                    
                    # 尝试修复常见的JSON格式问题
                    json_str = self._fix_json_format(json_str)
                    print(f"🔧 [修复] 修复后JSON: {json_str[:300]}...")
                    
                    # 尝试解析JSON
                    task_data = json.loads(json_str)
                    print(f"✅ [解析] JSON解析成功")
                    
                    # 验证必要字段
                    required_fields = ["stage", "title", "scenario", "task", "type"]
                    missing_fields = [field for field in required_fields if field not in task_data]
                    
                    if missing_fields:
                        raise ValueError(f"缺少必要字段: {missing_fields}")
                    
                    # 验证并修复选择题的options字段
                    if task_data.get('type') == 'choice':
                        if 'options' not in task_data or not isinstance(task_data['options'], list):
                            print(f"⚠️ [修复] 选择题缺少options字段，尝试从文本中提取")
                            task_data['options'] = self._extract_options_from_text(response)
                        
                        # 确保至少有4个选项
                        while len(task_data['options']) < 4:
                            task_data['options'].append(f"选项{len(task_data['options']) + 1}")
                        
                        print(f"📋 [选项] 找到{len(task_data['options'])}个选项: {task_data['options'][:2]}...")
                    
                    print(f"✅ [成功] 任务生成成功，类型: {task_data.get('type')}，重试次数: {retry_attempt + 1}")
                    return task_data
                    
                except json.JSONDecodeError as e:
                    error_pos = getattr(e, 'pos', -1)
                    error_line = getattr(e, 'lineno', -1)
                    error_col = getattr(e, 'colno', -1)
                    
                    print(f"❌ [重试{retry_attempt + 1}] JSON解析失败: {e}")
                    print(f"🔍 [错误位置] 行:{error_line}, 列:{error_col}, 位置:{error_pos}")
                    
                    if error_pos > 0 and error_pos < len(json_str):
                        context_start = max(0, error_pos - 50)
                        context_end = min(len(json_str), error_pos + 50)
                        context = json_str[context_start:context_end]
                        print(f"🔍 [错误上下文] ...{context}...")
                    
                    print(f"🔴 [完整JSON] {json_str}")
                    
                    if retry_attempt < max_retry_attempts - 1:
                        # 重新请求AI生成
                        print(f"🔄 [重试{retry_attempt + 2}] 重新请求AI生成任务...")
                        enhanced_user_prompt = user_prompt + f"\n\n⚠️ 上次生成的JSON格式有误，请确保返回完整有效的JSON格式！特别注意：\n1. 所有数组必须用 ] 正确闭合\n2. 所有对象必须用 }} 正确闭合\n3. options数组必须包含4个完整的字符串选项\n4. 不要在JSON末尾添加省略号或其他文本\n\n重试第{retry_attempt + 2}次:"
                        
                        response = self._make_request(
                            system_prompt=system_prompt,
                            user_prompt=enhanced_user_prompt,
                            temperature=0.6  # 降低温度以提高稳定性
                        )
                    else:
                        print(f"💥 [最终失败] 已达到最大重试次数，使用默认任务")
                        return self._get_default_task(current_stage)
                        
                except ValueError as e:
                    print(f"❌ [重试{retry_attempt + 1}] 数据验证失败: {e}")
                    if retry_attempt < max_retry_attempts - 1:
                        # ValueError也需要重新请求AI
                        print(f"🔄 [重试{retry_attempt + 2}] 数据验证失败，重新请求AI生成任务...")
                        enhanced_user_prompt = user_prompt + f"\n\n⚠️ 上次生成的数据不完整，请确保包含所有必要字段！\n重试第{retry_attempt + 2}次:"
                        response = self._make_request(
                            system_prompt=system_prompt,
                            user_prompt=enhanced_user_prompt,
                            temperature=0.6
                        )
                    else:
                        print(f"💥 [最终失败] 数据验证失败，使用默认任务")
                        return self._get_default_task(current_stage)
                        
                except Exception as e:
                    print(f"❌ [重试{retry_attempt + 1}] 其他错误: {e}")
                    if retry_attempt < max_retry_attempts - 1:
                        # 其他异常也重试
                        print(f"🔄 [重试{retry_attempt + 2}] 发生异常，重新请求AI生成任务...")
                        response = self._make_request(
                            system_prompt=system_prompt,
                            user_prompt=user_prompt,
                            temperature=0.8
                        )
                    else:
                        print(f"💥 [最终失败] 异常错误，使用默认任务")
                        return self._get_default_task(current_stage)
                
        except Exception as e:
            print(f"❌ [调试] 任务生成失败: {e}")
            import traceback
            print(f"🔴 [调试] 详细错误: {traceback.format_exc()}")
            return self._get_default_task(current_stage)
    
    def _extract_json_from_response(self, response: str) -> str:
        """从响应中提取JSON字符串"""
        print(f"📝 [提取JSON] 开始从响应中提取JSON")
        
        # 方法1：查找```json代码块
        if "```json" in response:
            print(f"📝 [提取JSON] 找到```json代码块")
            json_start = response.find("```json") + 7
            json_end = response.find("```", json_start)
            if json_end == -1:
                # 如果没有结束标记，取到文本末尾
                json_end = len(response)
                print(f"⚠️ [提取JSON] 未找到代码块结束标记，取到文本末尾")
            
            extracted = response[json_start:json_end].strip()
            print(f"📝 [提取JSON] 从代码块提取: {extracted[:100]}...")
            return extracted
        
        # 方法2：查找大括号包围的JSON
        elif "{" in response and "}" in response:
            print(f"📝 [提取JSON] 查找大括号包围的JSON")
            json_start = response.find("{")
            
            # 找到匹配的闭合括号
            brace_count = 0
            json_end = -1
            
            for i in range(json_start, len(response)):
                if response[i] == '{':
                    brace_count += 1
                elif response[i] == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        json_end = i + 1
                        break
            
            if json_end == -1:
                # 如果找不到匹配的闭合括号，取最后一个}
                json_end = response.rfind("}") + 1
                print(f"⚠️ [提取JSON] 找不到匹配的闭合括号，使用最后一个}}")
            
            extracted = response[json_start:json_end]
            print(f"📝 [提取JSON] 从大括号提取: {extracted[:100]}...")
            return extracted
        
        # 方法3：如果都没有，直接返回原文
        print(f"⚠️ [提取JSON] 未找到JSON结构，返回原始响应")
        return response.strip()
    
    def _fix_json_format(self, json_str: str) -> str:
        """修复常见的JSON格式问题"""
        import re
        
        # 移除前后空白
        json_str = json_str.strip()
        
        print(f"🔧 [JSON修复] 原始JSON: {json_str[:200]}...")
        
        # 修复缺少的大括号结尾
        if json_str.startswith('{') and not json_str.endswith('}'):
            print(f"🔧 [JSON修复] 检测到缺少大括号结尾")
            # 查找最后一个完整的字段
            lines = json_str.split('\n')
            fixed_lines = []
            for line in lines:
                line = line.strip()
                if line and not line.endswith('...') and ':' in line:
                    fixed_lines.append(line)
                elif line and line.endswith('"'):
                    fixed_lines.append(line)
            
            if fixed_lines:
                # 确保最后一行不以逗号结尾
                if fixed_lines[-1].endswith(','):
                    fixed_lines[-1] = fixed_lines[-1][:-1]
                
                json_str = '{\n' + '\n'.join(fixed_lines) + '\n}'
                print(f"🔧 [JSON修复] 修复大括号后: {json_str[:200]}...")
        
        # 修复缺少的数组结尾括号 - 增强版
        if '"options"' in json_str and '[' in json_str:
            print(f"🔧 [JSON修复] 检测到options数组，开始修复")
            
            # 查找 options 数组的开始位置
            options_pattern = r'"options"\s*:\s*\[(.*?)(?=\}\s*$|$)'
            options_match = re.search(options_pattern, json_str, re.DOTALL)
            
            if options_match:
                options_content = options_match.group(1).strip()
                print(f"🔧 [JSON修复] 找到options内容: {options_content[:100]}...")
                
                # 如果数组没有正确闭合
                if not options_content.endswith(']'):
                    print(f"🔧 [JSON修复] 数组未正确闭合，开始修复")
                    
                    # 方法1：查找最后一个完整的引号对
                    fixed_content = self._fix_incomplete_array(options_content)
                    
                    # 替换原有的options数组
                    json_str = re.sub(
                        r'"options"\s*:\s*\[.*?(?=\}\s*$|$)',
                        f'"options": [{fixed_content}]',
                        json_str,
                        flags=re.DOTALL
                    )
                    print(f"🔧 [JSON修复] 修复options后: {json_str[:200]}...")
        
        # 确保JSON对象正确闭合
        if json_str.startswith('{') and not json_str.endswith('}'):
            # 查找最后一个有效字段的位置
            last_valid_pos = -1
            for i in range(len(json_str) - 1, -1, -1):
                if json_str[i] in ['"', ']', '}']:
                    last_valid_pos = i
                    break
            
            if last_valid_pos > 0:
                json_str = json_str[:last_valid_pos + 1] + '}'
                print(f"🔧 [JSON修复] 强制闭合对象: {json_str[:200]}...")
        
        return json_str
    
    def _fix_incomplete_array(self, array_content: str) -> str:
        """修复不完整的数组内容"""
        import re
        
        # 移除末尾的省略号或其他无效内容
        array_content = re.sub(r'\.\.\.$', '', array_content).strip()
        
        # 查找所有完整的字符串项
        string_items = re.findall(r'"([^"]+)"', array_content)
        print(f"🔧 [数组修复] 找到{len(string_items)}个完整字符串项")
        
        # 如果找到的字符串项少于4个，添加默认选项
        if len(string_items) < 4:
            default_options = [
                "谨慎地评估当前情况",
                "采取直接有效的行动",
                "寻求他人的建议和帮助", 
                "依据角色性格做出选择"
            ]
            
            while len(string_items) < 4:
                string_items.append(default_options[len(string_items)])
            
            print(f"🔧 [数组修复] 补充默认选项，现有{len(string_items)}个选项")
        
        # 重新构建数组内容
        formatted_items = [f'"{item}"' for item in string_items[:4]]
        return ', '.join(formatted_items)
    
    def _extract_options_from_text(self, text: str) -> List[str]:
        """从文本中提取选项列表"""
        import re
        
        options = []
        
        # 方法1：查找引号包围的选项
        quote_options = re.findall(r'"([^"]{10,100})"', text)
        for option in quote_options:
            if any(keyword in option for keyword in ['选择', '行动', '决定', '做']):
                options.append(option)
        
        # 方法2：查找常见的选项模式
        if len(options) < 4:
            # 查找 A. B. C. D. 模式
            letter_options = re.findall(r'[ABCD][\.\uff09\)]\s*([^\n\r]{10,100})', text)
            options.extend(letter_options[:4-len(options)])
        
        # 方法3：查找数字编号模式
        if len(options) < 4:
            number_options = re.findall(r'[1-4][\.\uff09\)]\s*([^\n\r]{10,100})', text)
            options.extend(number_options[:4-len(options)])
        
        # 确保至少有4个选项
        default_options = [
            '谨慎地考虑下一步行动',
            '直接采取行动',
            '寻求帮助',
            '遵循角色背景的选择'
        ]
        
        while len(options) < 4:
            options.append(default_options[len(options)])
        
        return options[:4]  # 只返回前4个

    def judge_character_consistency(self, background: str, personality: str, decisions: List[Dict]) -> Dict:
        """判断角色行为一致性"""
        try:
            decisions_str = json.dumps(decisions, ensure_ascii=False)
            prompt = CHARACTER_CONSISTENCY_PROMPT.format(
                character_background=background,
                personality_settings=personality,
                decisions_log=decisions_str
            )
            
            response = self._make_request(prompt, temperature=0.3)
            
            # 解析JSON响应
            try:
                if "```json" in response:
                    json_start = response.find("```json") + 7
                    json_end = response.find("```", json_start)
                    json_str = response[json_start:json_end].strip()
                elif "{" in response and "}" in response:
                    json_start = response.find("{")
                    json_end = response.rfind("}") + 1
                    json_str = response[json_start:json_end]
                else:
                    json_str = response
                
                result = json.loads(json_str)
                
                # 验证必要字段
                if "is_consistent" not in result:
                    result["is_consistent"] = len(decisions) >= 10  # 简单的默认逻辑
                if "consistency_score" not in result:
                    result["consistency_score"] = 0.75
                if "awakening_result" not in result:
                    result["awakening_result"] = "觉醒成功" if result["is_consistent"] else "觉醒失败"
                
                return result
                
            except (json.JSONDecodeError, ValueError) as e:
                print(f"一致性判断JSON解析失败: {e}")
                # 返回默认判断结果
                return {
                    "is_consistent": len(decisions) >= 10,
                    "consistency_score": 0.75,
                    "analysis": {"values_consistency": 0.8, "behavior_pattern": 0.7, "personality_match": 0.8, "growth_trajectory": 0.7},
                    "feedback": "角色表现基本符合设定",
                    "awakening_result": "觉醒成功" if len(decisions) >= 10 else "觉醒失败"
                }
                
        except Exception as e:
            print(f"一致性判断失败: {e}")
            return {
                "is_consistent": False,
                "consistency_score": 0.5,
                "feedback": f"判断过程出现错误: {str(e)}",
                "awakening_result": "觉醒失败"
            }
    
    def generate_portrait(self, character_name: str, character_background: str) -> Optional[str]:
        """生成角色立绘
        
        Args:
            character_name: 角色名称
            character_background: 角色背景设定
            
        Returns:
            生成的立绘URL或None
        """
        try:
            prompt = PORTRAIT_GENERATION_PROMPT.format(
                character_name=character_name,
                character_background=character_background
            )
            
            # 注意：这里使用文本生成模型，实际上需要图像生成模型
            # 由于OpenRouter的免费模型不支持图像生成，这里返回默认描述
            response = self._make_request(prompt, temperature=0.8, max_tokens=500)
            
            # 由于当前模型限制，返回None表示暂时不支持立绘生成
            print(f"立绘生成描述: {response}")
            return None  # 暂时返回None，等待图像生成API支持
            
        except Exception as e:
            print(f"立绘生成失败: {e}")
            return None
    
    def generate_character_system_prompt(self, character_name: str, background: str, personality: str, adventure_summary: str) -> str:
        """生成觉醒角色的系统提示词"""
        return AWAKENED_CHARACTER_PROMPT.format(
            character_name=character_name,
            character_background=background,
            personality_settings=personality,
            adventure_summary=adventure_summary
        )
    
    def generate_battle_story(self, character_a: Dict, character_b: Dict) -> Dict:
        """生成对战故事"""
        try:
            prompt = BATTLE_STORY_PROMPT.format(
                character_a_name=character_a.get('name', '角色A'),
                character_a_background=character_a.get('background_story', ''),
                character_a_adventure=character_a.get('adventure_summary', ''),
                character_b_name=character_b.get('name', '角色B'),
                character_b_background=character_b.get('background_story', ''),
                character_b_adventure=character_b.get('adventure_summary', '')
            )
            
            response = self._make_request(prompt, temperature=0.8, max_tokens=3000)
            
            # 解析JSON响应
            try:
                if "```json" in response:
                    json_start = response.find("```json") + 7
                    json_end = response.find("```", json_start)
                    json_str = response[json_start:json_end].strip()
                elif "{" in response and "}" in response:
                    json_start = response.find("{")
                    json_end = response.rfind("}") + 1
                    json_str = response[json_start:json_end]
                else:
                    json_str = response
                
                result = json.loads(json_str)
                
                # 确保必要字段存在
                if "title" not in result:
                    result["title"] = f"{character_a.get('name', '角色A')} VS {character_b.get('name', '角色B')}"
                if "story" not in result:
                    result["story"] = "两位角色进行了一场精彩的对战..."
                if "winner" not in result:
                    result["winner"] = character_a.get('name', '角色A')
                
                return result
                
            except (json.JSONDecodeError, ValueError) as e:
                print(f"对战故事JSON解析失败: {e}")
                return self._get_default_battle_story(character_a, character_b)
                
        except Exception as e:
            print(f"对战故事生成失败: {e}")
            return self._get_default_battle_story(character_a, character_b)
    
    def chat_with_character(self, system_prompt: str, user_message: str, chat_history: List[Dict] = None) -> str:
        """与觉醒角色对话"""
        try:
            # 构建对话消息
            messages = [{"role": "system", "content": system_prompt}]
            
            if chat_history:
                messages.extend(chat_history[-10:])  # 只保留最近10条消息
            
            messages.append({"role": "user", "content": user_message})
            
            # 构建完整的prompt
            conversation = ""
            for msg in messages:
                role = msg["role"]
                content = msg["content"]
                if role == "system":
                    conversation += f"系统设定：{content}\n\n"
                elif role == "user":
                    conversation += f"玩家：{content}\n"
                elif role == "assistant":
                    conversation += f"角色：{content}\n"
            
            conversation += "角色："
            
            response = self._make_request(conversation, temperature=0.7, max_tokens=1000)
            return response.strip()
            
        except Exception as e:
            print(f"角色对话失败: {e}")
            return "抱歉，我现在无法回应你的消息。请稍后再试。"
    
    def _get_default_task(self, stage: int) -> Dict:
        """获取默认任务（当AI生成失败时使用）"""
        default_tasks = {
            1: {
                "stage": 1,
                "title": "寻找九又四分之三站台",
                "scenario": "你来到了繁忙的国王十字车站，周围都是匆忙的麻瓜。这里人声鼎沸，行李车轮滚动的声音与火车汽笛声混合在一起。你手中紧握着霍格沃茨的录取通知书，心中既兴奋又紧张。站台上的指示牌显示着1号站台到10号站台，但传说中的九又四分之三站台却无处可寻。你注意到有些奇怪装扮的人似乎在寻找着什么，他们的行李箱看起来格外古老，有些人甚至牵着看起来很不寻常的动物。时间一分一秒地过去，距离霍格沃茨特快列车发车的时间越来越近。你必须找到那个神秘的站台，否则就会错过开学第一天。",
                "task": "你会如何寻找九又四分之三站台？",
                "type": "choice",
                "location_type": "station",
                "options": [
                    "直接询问车站工作人员九又四分之三站台的位置",
                    "仔细观察第九站台和第十站台之间的墙壁",
                    "寻找看起来像巫师的人并悄悄跟随他们",
                    "在站台间来回走动，用魔法感知寻找异常"
                ]
            },
            2: {
                "stage": 2,
                "title": "霍格沃茨特快列车",
                "scenario": "你成功穿过了神奇的墙壁，眼前出现了一个全新的世界！九又四分之三站台上人头攒动，到处都是巫师家庭在为孩子们送行。巨大的深红色蒸汽火车停在站台边，车身上闪闪发光的字样写着'霍格沃茨特快列车'。白色的蒸汽从火车头喷涌而出，在空中形成美丽的云朵。你拖着行李箱走上火车，发现车厢里已经坐着不少和你年纪相仿的学生。有些人在兴奋地讨论着魔法，有些人则显得有些紧张。窗外，家长们在挥手告别，而你即将踏上前往魔法学校的奇妙旅程。",
                "task": "在火车上你遇到了一些同龄人，你会如何与他们交流？",
                "type": "open",
                "location_type": "train",
                "options": []
            },
            3: {
                "stage": 3,
                "title": "分院仪式前的等待",
                "scenario": "火车经过几个小时的行驶，终于抵达了霍格沃茨。你跟随其他一年级新生走下火车，眼前的景象让你震撼不已。巨大的城堡在夜空中巍然屹立，无数的窗户中透出温暖的黄色灯光，倒映在黑湖的水面上。巨人海格带领着你们乘坐小船穿越黑湖，城堡越来越近，它的雄伟和神秘让每个人都屏住了呼吸。现在你站在大厅外，即将参加分院仪式。你听说过四个学院：格兰芬多以勇敢著称，赫奇帕奇重视忠诚，拉文克劳崇尚智慧，斯莱特林追求野心。你的心中忐忑不安，不知道分院帽会把你分到哪个学院。",
                "task": "面对即将到来的分院仪式，你此刻的心情如何？你最希望被分到哪个学院，为什么？",
                "type": "open",
                "location_type": "academy",
                "options": []
            },
            4: {
                "stage": 4,
                "title": "第一堂魔法课",
                "scenario": "分院仪式结束了，你终于知道了自己的学院归属。经过一夜的休息，今天是你在霍格沃茨的第一堂正式魔法课。教室里弥漫着古老的魔法气息，墙上挂着各种神秘的魔法器具和药草标本。教授站在讲台前，手中握着一根精美的魔杖。其他同学都显得既兴奋又紧张，有些人在小声讨论着昨晚在寝室里的趣事，有些人则在翻阅着厚重的魔法教科书。你注意到课桌上放着各种从未见过的魔法用品，空气中似乎还飘浮着魔法的痕迹。这是你人生中第一次真正接触魔法学习，心中充满了期待。",
                "task": "你会如何对待你的第一堂魔法课？",
                "type": "choice",
                "location_type": "classroom",
                "options": [
                    "专心致志地听讲，记录每一个重要细节",
                    "积极举手回答问题，展现自己的求知欲",
                    "观察其他同学的表现，先了解课堂氛围",
                    "谨慎尝试魔法，避免在第一堂课出错"
                ]
            },
            5: {
                "stage": 5,
                "title": "图书馆探索",
                "scenario": "几天的学习生活让你逐渐适应了霍格沃茨的节奏。今天下午没有课程，你决定到传说中的霍格沃茨图书馆探索。这座图书馆据说收藏着整个魔法世界最珍贵的书籍。当你推开图书馆厚重的大门时，眼前的景象令你叹为观止：高耸的书架一排排延伸向远方，上面摆满了各种古老的魔法典籍。有些书会自己翻页，有些书的封面会微微发光，还有些书似乎在窃窃私语。图书管理员平斯夫人正在整理书籍，她的目光严厉地扫视着每一个学生。你发现有一个禁书区，那里的书籍被铁链锁着，散发着神秘而危险的气息。",
                "task": "在这个充满魔法的图书馆里，你最想做什么？",
                "type": "open",
                "location_type": "academy",
                "options": []
            }
        }
        
        # 如果没有预设任务，生成通用默认任务
        if stage not in default_tasks:
            task_types = ["choice", "open"]
            task_type = task_types[stage % 2]  # 交替使用选择题和开放题
            
            if task_type == "choice":
                return {
                    "stage": stage,
                    "title": f"魔法试炼第{stage}关",
                    "scenario": f"你的霍格沃茨冒险继续着。经过前面{stage-1}关的历练，你已经成长了许多。现在你面临着新的挑战，这是对你智慧、勇气和魔法能力的又一次考验。周围的环境充满了魔法的痕迹，空气中弥漫着神秘的能量。你必须做出明智的选择，这将影响你在霍格沃茨的未来发展。每一个决定都可能带来意想不到的后果，但这正是成长路上必须经历的。相信你的直觉，运用你学到的知识，勇敢地迎接这个挑战吧。",
                    "task": f"面对第{stage}关的挑战，你会如何应对？",
                    "type": "choice",
                    "location_type": "academy",
                    "options": [
                        "运用所学的魔法知识，谨慎分析当前情况",
                        "凭借直觉和勇气，果断采取行动",
                        "寻求朋友或教授的帮助和建议",
                        "结合理论与实践，制定周密的计划"
                    ]
                }
            else:
                return {
                    "stage": stage,
                    "title": f"魔法感悟第{stage}关",
                    "scenario": f"在霍格沃茨的学习生活中，你不断地遇到新的体验和挑战。第{stage}关不仅仅是对你魔法技能的测试，更是对你内心成长的考验。你发现魔法不仅仅是咒语和魔杖的组合，更是需要内心的力量和智慧的指引。在这个阶段，你需要深入思考自己的选择和行为，理解它们背后的意义。每一次的经历都在塑造着你的性格和价值观，让你成为一个更好的巫师。现在，面对这个需要深度思考的情况，你需要表达自己真实的想法和感受。",
                    "task": f"请描述在第{stage}关的经历中，你学到了什么？这些经历如何改变了你对魔法和自己的认识？",
                    "type": "open",
                    "location_type": "academy",
                    "options": []
                }
        
        return default_tasks[stage]
    
    def _get_default_battle_story(self, character_a: Dict, character_b: Dict) -> Dict:
        """获取默认对战故事"""
        return {
            "title": f"{character_a.get('name', '角色A')} VS {character_b.get('name', '角色B')}",
            "story": f"{character_a.get('name', '角色A')}和{character_b.get('name', '角色B')}进行了一场精彩的对战。经过激烈的较量，{character_a.get('name', '角色A')}获得了胜利。",
            "battle_summary": "一场精彩的对战",
            "winner": character_a.get('name', '角色A'),
            "reason": "凭借智慧和勇气获得胜利",
            "highlights": ["精彩的开局", "激烈的中盘较量", "决定性的终局"]
        }
    
    def test_connection(self) -> bool:
        """测试API连接"""
        try:
            response = self._make_request("Hello, this is a test.", max_tokens=50)
            return bool(response)
        except Exception as e:
            print(f"API连接测试失败: {e}")
            return False