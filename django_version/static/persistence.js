// Timer persistence - completely override existing timer
(function() {
    let globalTimer;
    let timeRemaining;
    
    // Get current user email
    function getCurrentUser() {
        const currentUser = JSON.parse(localStorage.getItem('currentUser') || '{}');
        return currentUser.email || localStorage.getItem('userEmail') || 'default_user';
    }
    
    // Save MCQ answer immediately when selected
    function saveAnswer(name, value) {
        const userEmail = getCurrentUser();
        const answers = JSON.parse(localStorage.getItem(`mcq_answers_${userEmail}`) || '{}');
        answers[name] = value;
        localStorage.setItem(`mcq_answers_${userEmail}`, JSON.stringify(answers));
    }
    
    // Restore MCQ answers on page load
    function restoreAnswers() {
        const userEmail = getCurrentUser();
        const answers = JSON.parse(localStorage.getItem(`mcq_answers_${userEmail}`) || '{}');
        Object.entries(answers).forEach(([name, value]) => {
            const radio = document.querySelector(`input[name="${name}"][value="${value}"]`);
            if (radio) radio.checked = true;
        });
    }
    

    
    // Get user-specific timer key
    function getTimerKey() {
        const userEmail = getCurrentUser();
        const path = window.location.pathname;
        if (path.includes('homepage')) return `timer_homepage_${userEmail}`;
        if (path.includes('coding-theory')) return `timer_coding_${userEmail}`;
        if (path.includes('logic-reasoning')) return `timer_logic_${userEmail}`;
        if (path.includes('programming-task')) return `timer_programming_${userEmail}`;
        return `timer_default_${userEmail}`;
    }
    
    // Start persistent timer
    function startPersistentTimer(minutes) {
        const timerElement = document.getElementById('timer');
        if (!timerElement) return;
        
        const timerKey = getTimerKey();
        
        // Check for existing timer
        const saved = localStorage.getItem(timerKey);
        if (saved) {
            const data = JSON.parse(saved);
            const elapsed = Math.floor((Date.now() - data.start) / 1000);
            timeRemaining = Math.max(0, data.total - elapsed);
        } else {
            // New timer
            timeRemaining = minutes * 60;
            localStorage.setItem(timerKey, JSON.stringify({
                start: Date.now(),
                total: timeRemaining
            }));
        }
        
        // Aggressively clear ALL existing timers
        if (globalTimer) clearInterval(globalTimer);
        if (window.examTimer) clearInterval(window.examTimer);
        if (window.timerInterval) clearInterval(window.timerInterval);
        
        // Clear all possible timer IDs (brute force approach)
        for (let i = 1; i < 1000; i++) {
            clearInterval(i);
        }
        
        // Start countdown
        globalTimer = setInterval(() => {
            const mins = Math.floor(timeRemaining / 60);
            const secs = timeRemaining % 60;
            timerElement.textContent = `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
            
            if (timeRemaining <= 0) {
                clearInterval(globalTimer);
                localStorage.removeItem(timerKey);
                alert('Time is up!');
                return;
            }
            timeRemaining--;
        }, 1000);
        
        // Completely disable all timer functions
        window.startTimer = function() { console.log('Timer disabled by persistence'); };
        window.examTimer = globalTimer;
        window.timeRemaining = timeRemaining;
    }
    
    // Initialize on page load
    document.addEventListener('DOMContentLoaded', function() {
        // Restore MCQ answers
        restoreAnswers();
        
        // Add listeners to radio buttons
        document.querySelectorAll('input[type="radio"]').forEach(radio => {
            radio.addEventListener('change', function() {
                saveAnswer(this.name, this.value);
            });
        });
        
        // Disable original timer functions immediately
        window.startTimer = function() { console.log('Timer disabled by persistence'); };
        window.updateTimer = function() { console.log('UpdateTimer disabled by persistence'); };
        
        // Start timer based on page
        const path = window.location.pathname;
        setTimeout(() => {
            if (path.includes('homepage')) startPersistentTimer(18);
            else if (path.includes('coding-theory')) startPersistentTimer(18);
            else if (path.includes('logic-reasoning')) startPersistentTimer(24);
            else if (path.includes('programming-task')) startPersistentTimer(60);
        }, 50);
    });
    

})();