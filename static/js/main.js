/**
 * 主要JavaScript功能
 */

// 全局变量
let loadingOverlay;

// 页面加载完成后初始化
$(document).ready(function() {
    initializeCommon();
});

/**
 * 初始化通用功能
 */
function initializeCommon() {
    // 初始化加载遮罩
    loadingOverlay = $('#loading-overlay');
    
    // 初始化工具提示
    if (typeof bootstrap !== 'undefined') {
        var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }
    
    // 初始化下拉框
    $('.dropdown-toggle').dropdown();
    
    // 自动隐藏flash消息
    setTimeout(function() {
        $('.alert').fadeOut();
    }, 5000);
    
    // 防止表单重复提交
    $('form').submit(function() {
        $(this).find('button[type="submit"]').prop('disabled', true);
    });
    
    // 图片加载错误处理
    $('img').on('error', function() {
        $(this).attr('src', '/static/images/placeholder.svg');
    });
}

/**
 * 显示加载动画
 * @param {string} message - 加载提示信息
 */
function showLoading(message = '正在处理中...') {
    if (loadingOverlay) {
        loadingOverlay.find('p').text(message);
        loadingOverlay.show();
    }
}

/**
 * 隐藏加载动画
 */
function hideLoading() {
    if (loadingOverlay) {
        loadingOverlay.hide();
    }
}

/**
 * 显示成功消息
 * @param {string} message - 成功消息
 */
function showSuccess(message) {
    showMessage(message, 'success');
}

/**
 * 显示错误消息
 * @param {string} message - 错误消息
 */
function showError(message) {
    showMessage(message, 'danger');
}

/**
 * 显示警告消息
 * @param {string} message - 警告消息
 */
function showWarning(message) {
    showMessage(message, 'warning');
}

/**
 * 显示消息
 * @param {string} message - 消息内容
 * @param {string} type - 消息类型 (success, danger, warning, info)
 */
function showMessage(message, type = 'info') {
    const alertHTML = `
        <div class="alert alert-${type} alert-dismissible fade show magic-alert" role="alert">
            <i class="fas fa-${getIconForType(type)} me-2"></i>
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    // 添加到flash消息区域
    let flashContainer = $('.flash-messages');
    if (flashContainer.length === 0) {
        flashContainer = $('<div class="flash-messages mt-3"></div>');
        $('.container').first().prepend(flashContainer);
    }
    
    flashContainer.append(alertHTML);
    
    // 自动隐藏
    setTimeout(function() {
        flashContainer.find('.alert').last().fadeOut();
    }, 5000);
}

/**
 * 根据类型获取图标
 * @param {string} type - 消息类型
 * @returns {string} 图标类名
 */
function getIconForType(type) {
    switch (type) {
        case 'success': return 'check-circle';
        case 'danger': return 'exclamation-circle';
        case 'warning': return 'exclamation-triangle';
        case 'info': return 'info-circle';
        default: return 'info-circle';
    }
}

/**
 * 确认对话框
 * @param {string} message - 确认消息
 * @param {function} callback - 确认后的回调函数
 */
function confirmDialog(message, callback) {
    if (confirm(message)) {
        callback();
    }
}

/**
 * 格式化文件大小
 * @param {number} bytes - 字节数
 * @returns {string} 格式化后的大小
 */
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

/**
 * 验证图片文件
 * @param {File} file - 文件对象
 * @returns {object} 验证结果
 */
function validateImageFile(file) {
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

/**
 * 预览图片文件
 * @param {File} file - 图片文件
 * @param {string} targetSelector - 目标img元素选择器
 */
function previewImage(file, targetSelector) {
    const reader = new FileReader();
    reader.onload = function(e) {
        $(targetSelector).attr('src', e.target.result);
    };
    reader.readAsDataURL(file);
}

/**
 * 复制文本到剪贴板
 * @param {string} text - 要复制的文本
 */
function copyToClipboard(text) {
    if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(function() {
            showSuccess('已复制到剪贴板');
        }, function() {
            showError('复制失败');
        });
    } else {
        // 兼容性处理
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
            showError('复制失败');
        }
        
        document.body.removeChild(textArea);
    }
}

/**
 * 防抖函数
 * @param {function} func - 要防抖的函数
 * @param {number} wait - 等待时间（毫秒）
 * @returns {function} 防抖后的函数
 */
function debounce(func, wait) {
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

/**
 * 节流函数
 * @param {function} func - 要节流的函数
 * @param {number} limit - 时间限制（毫秒）
 * @returns {function} 节流后的函数
 */
function throttle(func, limit) {
    let inThrottle;
    return function() {
        const args = arguments;
        const context = this;
        if (!inThrottle) {
            func.apply(context, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

/**
 * 格式化数字
 * @param {number} num - 数字
 * @returns {string} 格式化后的数字
 */
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

/**
 * 滚动到页面顶部
 */
function scrollToTop() {
    window.scrollTo({
        top: 0,
        behavior: 'smooth'
    });
}

/**
 * 获取URL参数
 * @param {string} name - 参数名
 * @returns {string|null} 参数值
 */
function getUrlParameter(name) {
    name = name.replace(/[\[]/, '\\[').replace(/[\]]/, '\\]');
    var regex = new RegExp('[\\?&]' + name + '=([^&#]*)');
    var results = regex.exec(location.search);
    return results === null ? null : decodeURIComponent(results[1].replace(/\+/g, ' '));
}

// 导出函数供其他脚本使用
window.GameUtils = {
    showLoading,
    hideLoading,
    showSuccess,
    showError,
    showWarning,
    showMessage,
    confirmDialog,
    formatFileSize,
    validateImageFile,
    previewImage,
    copyToClipboard,
    debounce,
    throttle,
    formatNumber,
    scrollToTop,
    getUrlParameter
};