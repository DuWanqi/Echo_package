// 冒险系统JavaScript功能

// 全局变量
let loadingModal = null;

// 页面加载完成后初始化
$(document).ready(function() {
    initializeAdventure();
});

// 初始化冒险系统
function initializeAdventure() {
    // 创建加载模态框
    createLoadingModal();
    
    // 初始化工具提示
    initializeTooltips();
    
    // 初始化表单验证
    initializeFormValidation();
    
    // 绑定全局事件
    bindGlobalEvents();
}

// 创建加载模态框
function createLoadingModal() {
    const modalHTML = `
        <div class="modal fade" id="loadingModal" tabindex="-1" data-bs-backdrop="static" data-bs-keyboard="false">
            <div class="modal-dialog modal-dialog-centered">
                <div class="modal-content magic-card">
                    <div class="modal-body text-center py-4">
                        <div class="spinner-border text-primary mb-3" role="status">
                            <span class="visually-hidden">加载中...</span>
                        </div>
                        <div id="loading-message">正在处理...</div>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    if (!$('#loadingModal').length) {
        $('body').append(modalHTML);
        loadingModal = new bootstrap.Modal(document.getElementById('loadingModal'));
    }
}

// 显示加载状态
function showLoading(message = '正在处理...') {
    $('#loading-message').text(message);
    if (loadingModal) {
        loadingModal.show();
    }
}

// 隐藏加载状态
function hideLoading() {
    if (loadingModal) {
        loadingModal.hide();
    }
}

// 显示成功消息
function showSuccess(message) {
    showAlert(message, 'success');
}

// 显示错误消息
function showError(message) {
    showAlert(message, 'danger');
}

// 显示警告消息
function showWarning(message) {
    showAlert(message, 'warning');
}

// 显示提示消息
function showInfo(message) {
    showAlert(message, 'info');
}

// 通用消息显示函数
function showAlert(message, type = 'info') {
    const alertId = 'alert-' + Date.now();
    const alertHTML = `
        <div id="${alertId}" class="alert alert-${type} alert-dismissible fade show position-fixed" 
             style="top: 20px; right: 20px; z-index: 9999; max-width: 400px;">
            <div class="d-flex align-items-center">
                <i class="fas ${getAlertIcon(type)} me-2"></i>
                <div>${message}</div>
            </div>
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    $('body').append(alertHTML);
    
    // 自动隐藏
    setTimeout(() => {
        $(`#${alertId}`).fadeOut(() => {
            $(`#${alertId}`).remove();
        });
    }, 5000);
}

// 获取警告图标
function getAlertIcon(type) {
    const icons = {
        'success': 'fa-check-circle',
        'danger': 'fa-exclamation-circle',
        'warning': 'fa-exclamation-triangle',
        'info': 'fa-info-circle'
    };
    return icons[type] || 'fa-info-circle';
}

// 初始化工具提示
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// 初始化表单验证
function initializeFormValidation() {
    // 实时验证表单字段
    $('form').on('input change', 'input, textarea, select', function() {
        validateField($(this));
    });
}

// 验证单个字段
function validateField($field) {
    const value = $field.val().trim();
    const fieldType = $field.attr('type') || $field.prop('tagName').toLowerCase();
    const required = $field.prop('required');
    
    let isValid = true;
    let message = '';
    
    // 必填验证
    if (required && !value) {
        isValid = false;
        message = '此字段为必填项';
    }
    
    // 特定类型验证
    switch (fieldType) {
        case 'email':
            if (value && !isValidEmail(value)) {
                isValid = false;
                message = '请输入有效的邮箱地址';
            }
            break;
        case 'textarea':
            const minLength = $field.attr('minlength');
            const maxLength = $field.attr('maxlength');
            if (minLength && value.length < parseInt(minLength)) {
                isValid = false;
                message = `至少需要${minLength}个字符`;
            } else if (maxLength && value.length > parseInt(maxLength)) {
                isValid = false;
                message = `不能超过${maxLength}个字符`;
            }
            break;
    }
    
    // 更新字段样式
    $field.removeClass('is-valid is-invalid');
    if (value) {
        $field.addClass(isValid ? 'is-valid' : 'is-invalid');
    }
    
    // 显示验证消息
    const feedbackEl = $field.siblings('.invalid-feedback, .valid-feedback');
    if (message) {
        if (feedbackEl.length) {
            feedbackEl.text(message);
        } else {
            $field.after(`<div class="${isValid ? 'valid' : 'invalid'}-feedback">${message}</div>`);
        }
    }
    
    return isValid;
}

// 验证邮箱格式
function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

// 绑定全局事件
function bindGlobalEvents() {
    // 防止表单重复提交
    $('form').on('submit', function() {
        const $submitBtn = $(this).find('button[type="submit"], input[type="submit"]');
        if ($submitBtn.data('submitting')) {
            return false;
        }
        
        $submitBtn.data('submitting', true).prop('disabled', true);
        
        // 5秒后重新启用按钮
        setTimeout(() => {
            $submitBtn.data('submitting', false).prop('disabled', false);
        }, 5000);
    });
    
    // Ctrl+Enter快速提交
    $(document).on('keydown', 'textarea', function(e) {
        if (e.ctrlKey && e.keyCode === 13) {
            $(this).closest('form').submit();
        }
    });
}

// 复制到剪贴板
function copyToClipboard(text) {
    if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(() => {
            showSuccess('已复制到剪贴板');
        }).catch(() => {
            fallbackCopyToClipboard(text);
        });
    } else {
        fallbackCopyToClipboard(text);
    }
}

// 备用复制方法
function fallbackCopyToClipboard(text) {
    const textArea = document.createElement('textarea');
    textArea.value = text;
    textArea.style.position = 'fixed';
    textArea.style.left = '-999999px';
    textArea.style.top = '-999999px';
    document.body.appendChild(textArea);
    textArea.focus();
    textArea.select();
    
    try {
        document.execCommand('copy');
        showSuccess('已复制到剪贴板');
    } catch (err) {
        showError('复制失败，请手动复制');
    }
    
    document.body.removeChild(textArea);
}

// 格式化时间
function formatTime(seconds) {
    if (seconds < 60) {
        return `${Math.round(seconds)}秒`;
    } else if (seconds < 3600) {
        const minutes = Math.floor(seconds / 60);
        const remainingSeconds = Math.round(seconds % 60);
        return `${minutes}分${remainingSeconds}秒`;
    } else {
        const hours = Math.floor(seconds / 3600);
        const minutes = Math.floor((seconds % 3600) / 60);
        return `${hours}小时${minutes}分钟`;
    }
}

// 格式化数字
function formatNumber(num) {
    if (num >= 1000000) {
        return (num / 1000000).toFixed(1) + 'M';
    } else if (num >= 1000) {
        return (num / 1000).toFixed(1) + 'K';
    }
    return num.toString();
}

// 节流函数
function throttle(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// 防抖函数
function debounce(func, wait, immediate) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            timeout = null;
            if (!immediate) func(...args);
        };
        const callNow = immediate && !timeout;
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
        if (callNow) func(...args);
    };
}

// 动画效果
function animateNumber(element, start, end, duration = 1000) {
    const range = end - start;
    const minTimer = 50;
    const stepTime = Math.abs(Math.floor(duration / range));
    const timer = stepTime < minTimer ? minTimer : stepTime;
    const steps = Math.ceil(duration / timer);
    const increment = range / steps;
    
    let current = start;
    let step = 0;
    
    const interval = setInterval(() => {
        current += increment;
        step++;
        
        if (step >= steps) {
            current = end;
            clearInterval(interval);
        }
        
        element.textContent = Math.round(current);
    }, timer);
}

// 滚动到元素
function scrollToElement(selector, offset = 0) {
    const element = $(selector);
    if (element.length) {
        $('html, body').animate({
            scrollTop: element.offset().top + offset
        }, 500);
    }
}

// 检查元素是否在视口中
function isElementInViewport(element) {
    const rect = element.getBoundingClientRect();
    return (
        rect.top >= 0 &&
        rect.left >= 0 &&
        rect.bottom <= (window.innerHeight || document.documentElement.clientHeight) &&
        rect.right <= (window.innerWidth || document.documentElement.clientWidth)
    );
}

// 懒加载图片
function lazyLoadImages() {
    const images = document.querySelectorAll('img[data-src]');
    
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.remove('lazy');
                imageObserver.unobserve(img);
            }
        });
    });
    
    images.forEach(img => {
        imageObserver.observe(img);
    });
}

// 本地存储操作
const Storage = {
    set(key, value) {
        try {
            localStorage.setItem(key, JSON.stringify(value));
        } catch (e) {
            console.warn('localStorage不可用:', e);
        }
    },
    
    get(key, defaultValue = null) {
        try {
            const item = localStorage.getItem(key);
            return item ? JSON.parse(item) : defaultValue;
        } catch (e) {
            console.warn('localStorage读取失败:', e);
            return defaultValue;
        }
    },
    
    remove(key) {
        try {
            localStorage.removeItem(key);
        } catch (e) {
            console.warn('localStorage删除失败:', e);
        }
    },
    
    clear() {
        try {
            localStorage.clear();
        } catch (e) {
            console.warn('localStorage清空失败:', e);
        }
    }
};

// 导出到全局
window.GameUtils = {
    showLoading,
    hideLoading,
    showSuccess,
    showError,
    showWarning,
    showInfo,
    copyToClipboard,
    formatTime,
    formatNumber,
    throttle,
    debounce,
    animateNumber,
    scrollToElement,
    isElementInViewport,
    lazyLoadImages,
    Storage
};