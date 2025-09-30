/**
 * 角色管理相关JavaScript功能
 */

/**
 * 显示错误消息 (兼容性函数)
 */
function showError(message) {
    if (window.GameUtils) {
        window.GameUtils.showError(message);
    } else {
        alert(message);  // fallback
    }
}

/**
 * 显示加载动画 (兼容性函数)
 */
function showLoading(message) {
    if (window.GameUtils) {
        window.GameUtils.showLoading(message);
    }
}

/**
 * 验证图片文件 (兼容性函数)
 */
function validateImageFile(file) {
    if (window.GameUtils) {
        return window.GameUtils.validateImageFile(file);
    }
    
    // fallback validation
    const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif'];
    const maxSize = 16 * 1024 * 1024; // 16MB
    
    if (!allowedTypes.includes(file.type)) {
        return {
            valid: false,
            error: '不支持的文件格式，请上传 JPG、PNG 或 GIF 格式的图片'
        };
    }
    
    if (file.size > maxSize) {
        return {
            valid: false,
            error: '文件大小不能超过 16MB'
        };
    }
    
    return { valid: true };
}

// 添加一个简单的测试函数
function testButtonClick() {
    console.log('Test button click function called!');
    alert('按钮点击测试成功！');
}

// 添加全局的步骤跳转函数
window.forceGoToStep = function(step) {
    console.log('=== FORCE GO TO STEP ===', step);
    
    // 隐藏所有步骤
    document.querySelectorAll('.step-content').forEach(el => {
        el.style.display = 'none';
    });
    
    // 显示目标步骤
    const target = document.getElementById(`step-${step}`);
    if (target) {
        target.style.display = 'block';
        currentStep = step;
        console.log('Successfully switched to step:', step);
    }
    
    // 更新指示器
    document.querySelectorAll('.step').forEach((el, idx) => {
        el.classList.remove('active');
        if (idx + 1 === step) {
            el.classList.add('active');
        }
    });
};

// 全局变量
let currentStep = 1;
let selectedPortraitOption = null;

// 页面加载完成后初始化
$(document).ready(function() {
    console.log('Character page loaded, initializing...');
    console.log('jQuery version:', $.fn.jquery);
    console.log('Document ready state:', document.readyState);
    
    // 检查是否在角色创建页面
    if ($('#create-character-form').length > 0) {
        console.log('Character creation form found, initializing...');
        
        // 延迟初始化，确保DOM完全加载
        setTimeout(function() {
            initializeCharacterCreation();
        }, 100);
    }
    
    // 检查是否在角色库页面
    if ($('#character-search').length > 0) {
        console.log('Character library found, initializing...');
        initializeCharacterLibrary();
    }
});

/**
 * 初始化角色创建功能
 */
function initializeCharacterCreation() {
    console.log('Starting character creation initialization...');
    
    // 初始化文件上传
    initializeImageUpload();
    
    // 初始化步骤导航
    initializeStepNavigation();
    
    // 初始化表单验证
    initializeFormValidation();
    
    // 初始化立绘选择
    initializePortraitOptions();
    
    // 强制启用第一步的下一步按钮（用于测试）
    const firstNextButton = document.querySelector('[data-next="2"]');
    if (firstNextButton) {
        console.log('Found first next button, enabling for testing...');
        firstNextButton.disabled = false;
        firstNextButton.style.opacity = '1';
        firstNextButton.style.pointerEvents = 'auto';
        firstNextButton.style.cursor = 'pointer';
        firstNextButton.style.zIndex = '9999';
        firstNextButton.style.position = 'relative';
        
        // 强制移除所有可能阻挡的样式
        firstNextButton.style.display = 'block';
        firstNextButton.style.visibility = 'visible';
        
        // 直接添加onclick属性
        firstNextButton.setAttribute('onclick', 'console.log("Direct onclick!"); goToStep(2); return false;');
    }
    
    console.log('Character creation initialization completed.');
    
    // 添加全局点击监听器用于调试
    document.addEventListener('click', function(e) {
        console.log('Global click detected on:', e.target);
        if (e.target.classList.contains('next-step') || e.target.classList.contains('prev-step')) {
            console.log('Step navigation button clicked globally!');
        }
    });
    
    // 使用jQuery事件委托来处理所有按钮点击
    $(document).off('click.stepnav').on('click.stepnav', '.next-step, .prev-step', function(e) {
        e.preventDefault();
        e.stopPropagation();
        
        console.log('=== JQUERY DELEGATION EVENT TRIGGERED ===');
        console.log('Clicked element:', this);
        console.log('Element classes:', this.className);
        
        if ($(this).hasClass('next-step')) {
            const targetStep = parseInt($(this).attr('data-next'));
            console.log('Next step target:', targetStep);
            if (targetStep) {
                goToStep(targetStep);
            }
        } else if ($(this).hasClass('prev-step')) {
            const targetStep = parseInt($(this).attr('data-prev'));
            console.log('Prev step target:', targetStep);
            if (targetStep) {
                goToStep(targetStep);
            }
        }
    });
}

/**
 * 初始化图片上传功能
 */
function initializeImageUpload() {
    // 角色图片上传
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('character-image');
    const previewContainer = document.getElementById('upload-preview');
    const previewImage = document.getElementById('preview-image');
    const placeholder = uploadArea ? uploadArea.querySelector('.upload-placeholder') : null;
    
    if (uploadArea && fileInput) {
        // 点击上传区域
        uploadArea.addEventListener('click', function() {
            fileInput.click();
        });
        
        // 文件选择
        fileInput.addEventListener('change', function(e) {
            console.log('File selected:', e.target.files);
            if (e.target.files.length > 0) {
                handleImageUpload(e.target.files[0], previewContainer, previewImage, placeholder);
            }
        });
        
        // 拖拽上传
        uploadArea.addEventListener('dragover', function(e) {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });
        
        uploadArea.addEventListener('dragleave', function(e) {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
        });
        
        uploadArea.addEventListener('drop', function(e) {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                fileInput.files = files;
                handleImageUpload(files[0], previewContainer, previewImage, placeholder);
            }
        });
    } else {
        console.error('Upload area or file input not found');
    }
    
    // 立绘图片上传
    const portraitUploadArea = document.getElementById('portrait-upload-area');
    const portraitFileInput = document.getElementById('portrait-image');
    const portraitPreview = document.getElementById('portrait-preview');
    const portraitPreviewImage = document.getElementById('portrait-preview-image');
    
    if (portraitUploadArea && portraitFileInput) {
        portraitUploadArea.addEventListener('click', function() {
            portraitFileInput.click();
        });
        
        portraitFileInput.addEventListener('change', function(e) {
            const placeholder = portraitUploadArea.querySelector('.upload-placeholder');
            handleImageUpload(e.target.files[0], portraitPreview, portraitPreviewImage, placeholder);
        });
    }
}

/**
 * 处理图片上传
 */
function handleImageUpload(file, previewContainer, previewImage, placeholder) {
    if (!file) return;
    
    // 验证文件
    const validation = validateImageFile(file);
    if (!validation.valid) {
        showError(validation.error);
        return;
    }
    
    // 显示预览
    const reader = new FileReader();
    reader.onload = function(e) {
        previewImage.src = e.target.result;
        placeholder.style.display = 'none';
        previewContainer.style.display = 'flex';
        
        // 验证步骤1 - 强制验证并启用按钮
        setTimeout(() => {
            validateStep1();
        }, 100);
    };
    reader.readAsDataURL(file);
}

/**
 * 更换角色图片
 */
function changeImage() {
    document.getElementById('character-image').click();
}

/**
 * 更换立绘图片
 */
function changePortrait() {
    document.getElementById('portrait-image').click();
}

/**
 * 初始化步骤导航
 */
function initializeStepNavigation() {
    console.log('Initializing step navigation...');
    
    // 检查DOM元素
    const form = document.getElementById('create-character-form');
    console.log('Form element found:', !!form);
    
    // 下一步按钮
    const nextButtons = document.querySelectorAll('.next-step');
    console.log('Found next buttons:', nextButtons.length);
    nextButtons.forEach((button, index) => {
        console.log(`Next button ${index}:`, button.outerHTML);
    });
    
    // 使用更强制的事件绑定方式
    nextButtons.forEach((button, index) => {
        console.log(`Setting up next button ${index}:`, button);
        
        // 检查按钮属性
        const nextStep = button.getAttribute('data-next');
        console.log(`Button ${index} data-next:`, nextStep);
        
        // 移除所有现有的事件监听器
        button.removeEventListener('click', null);
        
        // 添加多种事件绑定方式
        button.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            
            console.log('=== BUTTON CLICK EVENT TRIGGERED ===');
            console.log('Button clicked:', this);
            console.log('Button text:', this.textContent.trim());
            console.log('Button disabled:', this.disabled);
            console.log('Current step:', currentStep);
            
            const targetStep = parseInt(this.getAttribute('data-next'));
            console.log('Target next step:', targetStep);
            
            // 强制进入下一步（用于测试）
            if (targetStep === 2) {
                console.log('Forcing navigation to step 2...');
                goToStep(targetStep);
                return;
            }
            
            goToStep(targetStep);
        }, true); // 使用捕获阶段
        
        // 添加mousedown事件作为备用
        button.addEventListener('mousedown', function(e) {
            console.log('=== MOUSEDOWN EVENT TRIGGERED ===');
            const targetStep = parseInt(this.getAttribute('data-next'));
            if (targetStep) {
                setTimeout(() => goToStep(targetStep), 50);
            }
        });
    });
    
    // 上一步按钮
    const prevButtons = document.querySelectorAll('.prev-step');
    console.log('Found prev buttons:', prevButtons.length);
    
    prevButtons.forEach((button, index) => {
        console.log(`Setting up prev button ${index}:`, button);
        button.addEventListener('click', function(e) {
            e.preventDefault();
            console.log('Prev button clicked! Current step:', currentStep);
            
            const prevStep = parseInt(this.getAttribute('data-prev'));
            console.log('Target prev step:', prevStep);
            
            goToStep(prevStep);
        });
    });
    
    // 备用的jQuery事件绑定
    $('.next-step').off('click.backup').on('click.backup', function(e) {
        e.preventDefault();
        e.stopPropagation();
        console.log('=== JQUERY BACKUP EVENT TRIGGERED ===');
        console.log('jQuery button clicked:', this);
        
        const targetStep = parseInt($(this).attr('data-next'));
        console.log('jQuery target step:', targetStep);
        
        if (targetStep) {
            goToStep(targetStep);
        }
    });
    
    // 添加直接的按钮点击测试
    setTimeout(() => {
        const firstButton = document.querySelector('[data-next="2"]');
        if (firstButton) {
            console.log('Testing direct button click...');
            // 创建一个测试按钮来验证功能
            const testButton = document.createElement('button');
            testButton.textContent = '测试跳转到步骤2';
            testButton.className = 'btn btn-danger btn-sm';
            testButton.style.position = 'fixed';
            testButton.style.top = '10px';
            testButton.style.right = '10px';
            testButton.style.zIndex = '9999';
            testButton.onclick = () => {
                console.log('Test button clicked!');
                window.forceGoToStep(2);
            };
            document.body.appendChild(testButton);
                    
            // 添加更多测试按钮
            const testButton3 = document.createElement('button');
            testButton3.textContent = '跳转到步骤3';
            testButton3.className = 'btn btn-info btn-sm';
            testButton3.style.position = 'fixed';
            testButton3.style.top = '50px';
            testButton3.style.right = '10px';
            testButton3.style.zIndex = '9999';
            testButton3.onclick = () => {
                console.log('Test button 3 clicked!');
                window.forceGoToStep(3);
            };
            document.body.appendChild(testButton3);
                    
            const testButton1 = document.createElement('button');
            testButton1.textContent = '跳转到步骤1';
            testButton1.className = 'btn btn-warning btn-sm';
            testButton1.style.position = 'fixed';
            testButton1.style.top = '90px';
            testButton1.style.right = '10px';
            testButton1.style.zIndex = '9999';
            testButton1.onclick = () => {
                console.log('Test button 1 clicked!');
                window.forceGoToStep(1);
            };
            document.body.appendChild(testButton1);
        }
    }, 1000);
}

/**
 * 跳转到指定步骤
 */
function goToStep(step) {
    console.log('=== goToStep called ===');
    console.log('Target step:', step, 'Current step:', currentStep);
    
    if (step < 1 || step > 3) {
        console.log('Invalid step:', step);
        return;
    }
    
    // 简化验证，暂时允许跳转
    console.log('Skipping validation for testing...');
    
    // 隐藏当前步骤
    const currentStepElement = document.getElementById(`step-${currentStep}`);
    const currentStepIndicator = document.querySelector(`.step[data-step="${currentStep}"]`);
    
    if (currentStepElement) {
        currentStepElement.style.display = 'none';
        console.log('Hidden current step element:', currentStep);
    }
    
    if (currentStepIndicator) {
        currentStepIndicator.classList.remove('active');
        console.log('Removed active class from current step indicator:', currentStep);
    }
    
    // 显示新步骤
    currentStep = step;
    const newStepElement = document.getElementById(`step-${currentStep}`);
    const newStepIndicator = document.querySelector(`.step[data-step="${currentStep}"]`);
    
    if (newStepElement) {
        newStepElement.style.display = 'block';
        console.log('Showing new step element:', currentStep);
    } else {
        console.error('New step element not found:', `step-${currentStep}`);
    }
    
    if (newStepIndicator) {
        newStepIndicator.classList.add('active');
        console.log('Added active class to new step indicator:', currentStep);
    } else {
        console.error('New step indicator not found:', `step-${currentStep}`);
    }
    
    // 标记已完成的步骤
    for (let i = 1; i < currentStep; i++) {
        const completedStep = document.querySelector(`.step[data-step="${i}"]`);
        if (completedStep) {
            completedStep.classList.add('completed');
        }
    }
    
    // 滚动到顶部
    window.scrollTo({ top: 0, behavior: 'smooth' });
    
    console.log('Step transition completed. New current step:', currentStep);
}

/**
 * 验证当前步骤
 */
function validateCurrentStep() {
    switch (currentStep) {
        case 1:
            return validateStep1();
        case 2:
            return validateStep2();
        case 3:
            return validateStep3();
        default:
            return true;
    }
}

/**
 * 验证步骤1
 */
function validateStep1() {
    console.log('validateStep1 called');
    
    const fileInput = document.getElementById('character-image');
    const nextButton = document.querySelector('[data-next="2"]');
    
    console.log('File input found:', !!fileInput);
    console.log('Next button found:', !!nextButton);
    
    const isValid = fileInput && fileInput.files && fileInput.files.length > 0;
    
    console.log('validateStep1 result:', { 
        isValid, 
        fileCount: fileInput ? fileInput.files.length : 0,
        files: fileInput ? Array.from(fileInput.files).map(f => f.name) : []
    });
    
    if (nextButton) {
        nextButton.disabled = !isValid;
        nextButton.style.opacity = isValid ? '1' : '0.5';
        nextButton.style.pointerEvents = isValid ? 'auto' : 'none';
        console.log('Button state updated:', {
            disabled: nextButton.disabled,
            opacity: nextButton.style.opacity,
            pointerEvents: nextButton.style.pointerEvents
        });
    }
    
    if (!isValid && currentStep > 1) {
        showError('请先上传角色图片');
        return false;
    }
    
    return isValid;
}

/**
 * 验证步骤2
 */
function validateStep2() {
    const name = document.getElementById('character-name').value.trim();
    const background = document.getElementById('background-story').value.trim();
    const personality = document.getElementById('personality-settings').value.trim();
    
    const isValid = name.length > 0 && 
                   background.length >= 10 && 
                   personality.length >= 10;
    
    const nextButton = document.querySelector('[data-next="3"]');
    if (nextButton) {
        nextButton.disabled = !isValid;
    }
    
    if (!isValid && currentStep > 2) {
        if (!name) {
            showError('请输入角色名称');
        } else if (background.length < 10) {
            showError('背景故事至少需要10个字符');
        } else if (personality.length < 10) {
            showError('性格特征至少需要10个字符');
        }
        return false;
    }
    
    return true;
}

/**
 * 验证步骤3
 */
function validateStep3() {
    const submitButton = document.getElementById('create-submit');
    
    if (selectedPortraitOption === 'ai-generate') {
        submitButton.disabled = false;
        return true;
    } else if (selectedPortraitOption === 'manual-upload') {
        const portraitInput = document.getElementById('portrait-image');
        const isValid = portraitInput.files.length > 0;
        submitButton.disabled = !isValid;
        
        if (!isValid && currentStep === 3) {
            showError('请上传立绘图片或选择AI生成');
            return false;
        }
        
        return isValid;
    }
    
    submitButton.disabled = true;
    return false;
}

/**
 * 初始化表单验证
 */
function initializeFormValidation() {
    // 实时验证角色名称
    const nameInput = document.getElementById('character-name');
    if (nameInput) {
        nameInput.addEventListener('input', function() {
            validateStep2();
        });
    }
    
    // 实时验证背景故事
    const backgroundInput = document.getElementById('background-story');
    if (backgroundInput) {
        backgroundInput.addEventListener('input', function() {
            const count = this.value.length;
            document.getElementById('background-count').textContent = count;
            validateStep2();
        });
    }
    
    // 实时验证性格特征
    const personalityInput = document.getElementById('personality-settings');
    if (personalityInput) {
        personalityInput.addEventListener('input', function() {
            const count = this.value.length;
            document.getElementById('personality-count').textContent = count;
            validateStep2();
        });
    }
    
    // 表单提交验证
    const form = document.getElementById('create-character-form');
    if (form) {
        form.addEventListener('submit', function(e) {
            if (!validateAllSteps()) {
                e.preventDefault();
                if (window.GameUtils) {
                    window.GameUtils.showError('请完成所有必填项');
                } else {
                    showError('请完成所有必填项');
                }
                return false;
            }
            
            // 显示加载动画
            if (window.GameUtils) {
                window.GameUtils.showLoading('正在创建角色...');
            } else {
                showLoading('正在创建角色...');
            }
        });
    }
}

/**
 * 验证所有步骤
 */
function validateAllSteps() {
    return validateStep1() && validateStep2() && validateStep3();
}

/**
 * 初始化立绘选择
 */
function initializePortraitOptions() {
    const optionButtons = document.querySelectorAll('.option-btn');
    const generatePortraitInput = document.getElementById('generate-portrait');
    const portraitUploadSection = document.getElementById('portrait-upload-section');
    
    optionButtons.forEach(button => {
        button.addEventListener('click', function() {
            const option = this.closest('.portrait-option');
            const optionType = option.getAttribute('data-option');
            
            // 清除之前的选择
            document.querySelectorAll('.portrait-option').forEach(opt => {
                opt.classList.remove('selected');
            });
            
            // 选中当前选项
            option.classList.add('selected');
            selectedPortraitOption = optionType;
            
            if (optionType === 'ai-generate') {
                generatePortraitInput.value = 'true';
                portraitUploadSection.style.display = 'none';
            } else if (optionType === 'manual-upload') {
                generatePortraitInput.value = 'false';
                portraitUploadSection.style.display = 'block';
            }
            
            validateStep3();
        });
    });
    
    // 立绘文件选择时验证
    const portraitInput = document.getElementById('portrait-image');
    if (portraitInput) {
        portraitInput.addEventListener('change', function() {
            validateStep3();
        });
    }
}

/**
 * 角色库相关功能
 */
function initializeCharacterLibrary() {
    // 初始化搜索功能
    initSearchButton();
    
    // 过滤功能
    const awakenedFilter = document.getElementById('awakened-filter');
    if (awakenedFilter) {
        awakenedFilter.addEventListener('change', performSearch);
    }
    
    // 初始化删除确认
    const deleteButtons = document.querySelectorAll('.delete-character');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const characterName = this.getAttribute('data-character-name');
            const deleteUrl = this.getAttribute('href');
            
            if (confirm(`确定要删除角色「${characterName}」吗？此操作不可撤销。`)) {
                window.location.href = deleteUrl;
            }
        });
    });
}

/**
 * 执行搜索
 */
function performSearch() {
    const searchInput = document.getElementById('character-search');
    const awakenedFilter = document.getElementById('awakened-filter');
    
    const params = new URLSearchParams();
    
    if (searchInput && searchInput.value.trim()) {
        params.set('search', searchInput.value.trim());
    }
    
    if (awakenedFilter && awakenedFilter.checked) {
        params.set('awakened_only', 'true');
    }
    
    const url = new URL(window.location);
    url.search = params.toString();
    
    window.location.href = url.toString();
}

/**
 * 初始化搜索按钮事件
 */
function initSearchButton() {
    const searchButton = document.getElementById('search-button');
    if (searchButton) {
        searchButton.addEventListener('click', performSearch);
    }
    
    const searchInput = document.getElementById('character-search');
    if (searchInput) {
        searchInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                performSearch();
            }
        });
    }
}

/**
 * 删除角色确认
 */
function confirmDeleteCharacter(characterId, characterName) {
    if (confirm(`确定要删除角色「${characterName}」吗？此操作不可撤销。`)) {
        // 创建表单并提交
        const form = document.createElement('form');
        form.method = 'POST';
        form.action = `/character/${characterId}/delete`;
        
        document.body.appendChild(form);
        form.submit();
    }
}

/**
 * 开始与角色对话
 */
function startCharacterChat(characterId) {
    window.location.href = `/character/${characterId}/chat`;
}

/**
 * 查看角色详情
 */
function viewCharacterDetail(characterId) {
    window.location.href = `/character/${characterId}`;
}