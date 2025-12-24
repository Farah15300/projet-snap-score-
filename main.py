import sys, platform, os, pyautogui, keyboard, time, json, random
from colorama import Fore, Style, Back, init
from datetime import datetime, timedelta
import threading
import winsound
from collections import deque
import statistics
from PIL import ImageGrab
import numpy as np

tutorial_video = "https://www.youtube.com/watch?v=hHtRoHRPxag"
version = "7.0.0-ADAPTIVE-LEARNING"
credits = "github.com/useragents"

loop_delay = 2
click_delay = 0.3
position_delay = 0.2
stats_file = "snap_stats.json"
profiles_file = "snap_profiles.json"
config_file = "bot_config.json"
learning_file = "adaptive_learning.json"
backup_interval = 300

init(autoreset=True, convert=True)

# ==================== APPRENTISSAGE ADAPTATIF ====================
class AdaptiveLearning:
    """Apprend les temps de chargement spécifiques à TON PC"""
    
    def __init__(self):
        self.timing_data = {
            'camera_to_photo': [],
            'photo_to_send': [],
            'send_to_shortcut': [],
            'shortcut_to_contacts': [],
            'contacts_to_send': [],
            'send_to_ready': []
        }
        self.learned_delays = {}
        self.load_learning()
    
    def load_learning(self):
        """Charge les données apprises précédemment"""
        try:
            with open(learning_file, 'r') as f:
                data = json.load(f)
                self.timing_data = data.get('timing_data', self.timing_data)
                self.learned_delays = data.get('learned_delays', {})
        except:
            pass
    
    def save_learning(self):
        """Sauvegarde l'apprentissage"""
        data = {
            'timing_data': self.timing_data,
            'learned_delays': self.learned_delays
        }
        with open(learning_file, 'w') as f:
            json.dump(data, f, indent=4)
    
    def record_timing(self, action, duration):
        """Enregistre un temps d'action"""
        if action in self.timing_data:
            self.timing_data[action].append(duration)
            if len(self.timing_data[action]) > 100:
                self.timing_data[action].pop(0)
            
            self.learned_delays[action] = self.calculate_optimal_delay(action)
    
    def calculate_optimal_delay(self, action):
        """Calcule le délai optimal basé sur l'historique"""
        if not self.timing_data[action]:
            return 0.3
        
        times = self.timing_data[action]
        avg = statistics.mean(times)
        margin = avg * 0.2
        return min(avg + margin, 2.0)
    
    def get_delay(self, action, base_delay=0.3):
        """Retourne le délai optimal pour cette action"""
        if action in self.learned_delays and len(self.timing_data[action]) >= 10:
            return self.learned_delays[action]
        else:
            return base_delay
    
    def get_stats(self):
        """Stats d'apprentissage"""
        total_samples = sum(len(v) for v in self.timing_data.values())
        return {
            'total_samples': total_samples,
            'actions_learned': len([k for k, v in self.timing_data.items() if len(v) >= 10]),
            'avg_delays': {k: f"{v:.3f}s" for k, v in self.learned_delays.items()}
        }

class VisualDetector:
    """Détecte visuellement si l'UI est prête"""
    
    def __init__(self):
        self.last_screenshot = None
        self.change_threshold = 0.05
    
    def wait_for_ui_change(self, region, timeout=3):
        """Attend que l'UI change"""
        start = time.time()
        initial = self.capture_region(region)
        
        while time.time() - start < timeout:
            time.sleep(0.05)
            current = self.capture_region(region)
            
            if self.has_changed(initial, current):
                return True
        
        return False
    
    def capture_region(self, region):
        """Capture une région de l'écran"""
        try:
            x, y, w, h = region
            img = ImageGrab.grab(bbox=(x, y, x+w, y+h))
            return np.array(img)
        except:
            return None
    
    def has_changed(self, img1, img2):
        """Compare 2 images pour détecter un changement"""
        if img1 is None or img2 is None:
            return False
        
        try:
            diff = np.abs(img1.astype(float) - img2.astype(float))
            change_ratio = np.mean(diff) / 255.0
            return change_ratio > self.change_threshold
        except:
            return False

class SmartSynchronizer:
    def __init__(self, adaptive_learning=None):
        self.last_action_time = time.time()
        self.action_times = deque(maxlen=50)
        self.avg_action_time = 0
        self.adaptive = adaptive_learning
        
    def wait_smart(self, action_name, base_delay):
        """Attend intelligemment en utilisant l'apprentissage"""
        if self.adaptive:
            delay = self.adaptive.get_delay(action_name, base_delay)
        else:
            delay = base_delay
        
        start = time.time()
        time.sleep(delay)
        duration = time.time() - start
        
        if self.adaptive:
            self.adaptive.record_timing(action_name, duration)
        
        return duration

class AIOptimizer:
    def __init__(self):
        self.performance_history = deque(maxlen=100)
        self.optimal_delay = 0.2
        self.adaptations = 0
        self.performance_trend = []
        self.sync_errors = 0
        
    def record_performance(self, speed, success=True):
        self.performance_history.append({
            'speed': speed,
            'delay': self.optimal_delay,
            'success': success,
            'timestamp': time.time()
        })
        
        if not success:
            self.sync_errors += 1
            if self.sync_errors > 3:
                self.optimal_delay = min(self.optimal_delay * 1.15, 1.0)
                self.sync_errors = 0
        
        if len(self.performance_history) >= 10:
            self.analyze_and_adapt()
    
    def analyze_and_adapt(self):
        recent = list(self.performance_history)[-10:]
        avg_speed = statistics.mean([p['speed'] for p in recent])
        
        if len(self.performance_trend) > 0:
            last_avg = self.performance_trend[-1]
            
            if avg_speed < last_avg * 0.95:
                self.optimal_delay = min(self.optimal_delay * 1.05, 1.0)
                self.adaptations += 1
                return "STABILISATION"
            elif avg_speed > last_avg * 1.05:
                if self.sync_errors == 0:
                    self.optimal_delay = max(self.optimal_delay * 0.95, 0.1)
                    self.adaptations += 1
                return "ACCÉLÉRATION"
        
        self.performance_trend.append(avg_speed)
        if len(self.performance_trend) > 20:
            self.performance_trend.pop(0)
        
        return "STABLE"
    
    def get_optimal_delay(self):
        return max(0.1, self.optimal_delay + random.uniform(-0.01, 0.01))
    
    def get_prediction(self):
        if len(self.performance_history) < 5:
            return None
        
        recent_speeds = [p['speed'] for p in list(self.performance_history)[-10:]]
        avg = statistics.mean(recent_speeds)
        trend = "↗️" if len(recent_speeds) > 1 and recent_speeds[-1] > recent_speeds[0] else "↘️"
        
        return {
            'predicted_speed': avg * 1.1,
            'trend': trend,
            'sync_health': 100 - (self.sync_errors * 10)
        }
    
    def get_stats(self):
        if not self.performance_history:
            return None
        
        speeds = [p['speed'] for p in self.performance_history]
        success_count = sum(1 for p in self.performance_history if p['success'])
        success_rate = (success_count / len(self.performance_history)) * 100
        
        return {
            'avg_speed': statistics.mean(speeds),
            'max_speed': max(speeds),
            'adaptations': self.adaptations,
            'optimal_delay': self.optimal_delay,
            'success_rate': success_rate
        }

class SmartRecommender:
    def __init__(self, stats):
        self.stats = stats
        
    def get_recommendations(self, current_config):
        recommendations = []
        
        if not current_config.adaptive_mode:
            recommendations.append({'message': '🧠 Active le Mode Adaptatif!'})
        
        if not current_config.ultra_speed:
            recommendations.append({'message': '⚡ Active ULTRA SPEED!'})
        
        return recommendations

def beep(frequency=1000, duration=200):
    try:
        if platform.system() == "Windows":
            winsound.Beep(frequency, duration)
    except:
        pass

def clear():
    if platform.system() == "Windows":
        os.system("cls")
    else:
        os.system("clear")

def title(x):
    if sys.platform.startswith('win'):
        import ctypes
        ctypes.windll.kernel32.SetConsoleTitleW(x)
    else:
        sys.stdout.write(f"\33]0;{x}\a")
        sys.stdout.flush()

def nice_print(x, status="-", color=Fore.WHITE):
    print(f"{color}[{Fore.RED}{status}{color}] {x}")

def gradient_text(text):
    colors = [Fore.RED, Fore.LIGHTRED_EX, Fore.YELLOW, Fore.LIGHTYELLOW_EX, Fore.CYAN, Fore.LIGHTCYAN_EX, Fore.MAGENTA]
    result = ""
    for i, char in enumerate(text):
        result += colors[i % len(colors)] + char
    return result + Style.RESET_ALL

a_text = rf"""
  ____                  _    ____    _    ____ _____ _____     _______ 
 / ___| _ __   __ _ _ _/ \  |  _ \  / \  |  _ \_   _|_ _\ \   / / ____|
 \___ \| '_ \ / _` | __/ _ \ | | | |/ _ \ | |_) || |  | | \ \ / /|  _|  
  ___) | | | | (_| | |/ ___ \| |_| / ___ \|  __/ | |  | |  \ V / | |___ 
 |____/|_| |_|\__,_|_/_/   \_\____/_/   \_\_|    |_| |___|  \_/  |_____|
                       {credits} v{version} 🧠"""

class BotConfig:
    def __init__(self):
        self.load_config()
        self.ai_optimizer = None
        self.adaptive_learning = AdaptiveLearning()
        self.synchronizer = SmartSynchronizer(self.adaptive_learning)
        self.visual_detector = VisualDetector()
    
    def load_config(self):
        try:
            with open(config_file, 'r') as f:
                data = json.load(f)
                self.turbo_mode = data.get('turbo_mode', False)
                self.sound_effects = data.get('sound_effects', True)
                self.hyper_turbo = data.get('hyper_turbo', False)
                self.ninja_mode = data.get('ninja_mode', False)
                self.burst_mode = data.get('burst_mode', False)
                self.smart_pause = data.get('smart_pause', False)
                self.smart_pause_interval = data.get('smart_pause_interval', 100)
                self.smart_pause_duration = data.get('smart_pause_duration', 30)
                self.burst_count = data.get('burst_count', 50)
                self.burst_pause = data.get('burst_pause', 60)
                self.ai_mode = data.get('ai_mode', False)
                self.stealth_mode = data.get('stealth_mode', False)
                self.random_delay = data.get('random_delay', False)
                self.smart_sync = data.get('smart_sync', True)
                self.ultra_speed = data.get('ultra_speed', False)
                self.adaptive_mode = data.get('adaptive_mode', True)
        except:
            self.turbo_mode = False
            self.sound_effects = True
            self.hyper_turbo = False
            self.ninja_mode = False
            self.burst_mode = False
            self.smart_pause = False
            self.smart_pause_interval = 100
            self.smart_pause_duration = 30
            self.burst_count = 50
            self.burst_pause = 60
            self.ai_mode = False
            self.stealth_mode = False
            self.random_delay = False
            self.smart_sync = True
            self.ultra_speed = False
            self.adaptive_mode = True
    
    def save_config(self):
        data = {
            'turbo_mode': self.turbo_mode,
            'sound_effects': self.sound_effects,
            'hyper_turbo': self.hyper_turbo,
            'ninja_mode': self.ninja_mode,
            'burst_mode': self.burst_mode,
            'smart_pause': self.smart_pause,
            'smart_pause_interval': self.smart_pause_interval,
            'smart_pause_duration': self.smart_pause_duration,
            'burst_count': self.burst_count,
            'burst_pause': self.burst_pause,
            'ai_mode': self.ai_mode,
            'stealth_mode': self.stealth_mode,
            'random_delay': self.random_delay,
            'smart_sync': self.smart_sync,
            'ultra_speed': self.ultra_speed,
            'adaptive_mode': self.adaptive_mode
        }
        with open(config_file, 'w') as f:
            json.dump(data, f, indent=4)

class Statistics:
    def __init__(self):
        self.load_stats()
        self.last_backup = time.time()
    
    def load_stats(self):
        try:
            with open(stats_file, 'r') as f:
                data = json.load(f)
                self.total_snaps = data.get('total_snaps', 0)
                self.total_sessions = data.get('total_sessions', 0)
                self.best_session = data.get('best_session', 0)
                self.total_time = data.get('total_time', 0)
                self.achievements = data.get('achievements', [])
                self.fastest_speed = data.get('fastest_speed', 0)
        except:
            self.total_snaps = 0
            self.total_sessions = 0
            self.best_session = 0
            self.total_time = 0
            self.achievements = []
            self.fastest_speed = 0
    
    def save_stats(self):
        data = {
            'total_snaps': self.total_snaps,
            'total_sessions': self.total_sessions,
            'best_session': self.best_session,
            'total_time': self.total_time,
            'achievements': self.achievements,
            'fastest_speed': self.fastest_speed
        }
        with open(stats_file, 'w') as f:
            json.dump(data, f, indent=4)
    
    def auto_backup(self):
        if time.time() - self.last_backup >= backup_interval:
            self.save_stats()
            self.last_backup = time.time()
    
    def check_achievements(self, session_snaps, speed=0):
        new = []
        if session_snaps >= 100 and "Centurion" not in self.achievements:
            new.append("🏆 Centurion")
            self.achievements.append("Centurion")
        if session_snaps >= 500 and "Guerrier" not in self.achievements:
            new.append("🔥 Guerrier")
            self.achievements.append("Guerrier")
        if session_snaps >= 1000 and "Légende" not in self.achievements:
            new.append("👑 Légende")
            self.achievements.append("Légende")
        if speed >= 150 and "Flash" not in self.achievements:
            new.append("⚡ Flash")
            self.achievements.append("Flash")
        if speed >= 200 and "Sonic" not in self.achievements:
            new.append("🚀 Sonic")
            self.achievements.append("Sonic")
        return new
    
    def update_session(self, snaps, duration, speed=0):
        self.total_snaps += snaps
        self.total_sessions += 1
        self.total_time += duration
        if snaps > self.best_session:
            self.best_session = snaps
        if speed > self.fastest_speed:
            self.fastest_speed = speed
        self.save_stats()
    
    def display(self):
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"{Fore.YELLOW}📊 STATS")
        print(f"{Fore.CYAN}{'='*70}")
        print(f"{Fore.GREEN}🎯 Total: {Fore.WHITE}{self.total_snaps:,}")
        print(f"{Fore.GREEN}🔥 Sessions: {Fore.WHITE}{self.total_sessions}")
        print(f"{Fore.GREEN}👑 Record: {Fore.WHITE}{self.best_session:,}")
        print(f"{Fore.GREEN}⚡ Max: {Fore.WHITE}{self.fastest_speed:.0f}/min")
        if self.achievements:
            print(f"\n{Fore.YELLOW}🏆 SUCCÈS ({len(self.achievements)})")
            for a in self.achievements:
                print(f"{Fore.CYAN}  • {a}")
        print(f"{Fore.CYAN}{'='*70}\n")

class ProfileManager:
    def __init__(self):
        self.load_profiles()
    
    def load_profiles(self):
        try:
            with open(profiles_file, 'r') as f:
                self.profiles = json.load(f)
        except:
            self.profiles = {}
    
    def save_profiles(self):
        with open(profiles_file, 'w') as f:
            json.dump(self.profiles, f, indent=4)
    
    def save_profile(self, name, positions, num_people):
        self.profiles[name] = {
            'positions': positions,
            'num_people': num_people,
            'created': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.save_profiles()
        nice_print(f"'{name}' sauvegardé!", "✓", Fore.GREEN)
    
    def list_profiles(self):
        if not self.profiles:
            return None
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"{Fore.YELLOW}💾 PROFILS")
        print(f"{Fore.CYAN}{'='*70}")
        for i, (name, data) in enumerate(self.profiles.items(), 1):
            print(f"{Fore.GREEN}[{i}] {Fore.WHITE}{name} ({data['num_people']} pers.)")
        print(f"{Fore.CYAN}{'='*70}\n")
        return list(self.profiles.keys())
    
    def load_profile(self, name):
        return self.profiles.get(name)
    # ===== COLLE CETTE PARTIE APRÈS LA PARTIE 1 =====

class snap_bot:
    def __init__(self, config, goal=None):
        self.sent_snaps = 0
        self.first_try = True
        self.person_positions = []
        self.running = True
        self.paused = False
        self.session_start = time.time()
        self.config = config
        self.milestone_announced = set()
        self.goal = goal
        self.goal_reached = False
        self.burst_counter = 0
        self.in_burst_pause = False
        self.smart_pause_counter = 0
        self.speed_samples = []
        self.sync_failures = 0
        
    def emergency_stop_listener(self):
        while self.running:
            if keyboard.is_pressed("esc"):
                self.running = False
                if self.config.sound_effects:
                    beep(400, 300)
                nice_print("🛑 ARRÊT!", "!", Fore.RED)
                time.sleep(1)
                break
            if keyboard.is_pressed("p"):
                self.paused = not self.paused
                if self.paused:
                    if self.config.sound_effects:
                        beep(800, 200)
                    nice_print("⏸️  PAUSE - P pour reprendre", "⏸", Fore.YELLOW)
                else:
                    if self.config.sound_effects:
                        beep(1000, 200)
                    nice_print("▶️  REPRISE", "▶", Fore.GREEN)
                time.sleep(0.5)
            time.sleep(0.1)

    def get_positions_turbo(self, num_people):
        positions = {}
        nice_print("🚀 Enregistrement!", "🚀", Fore.CYAN)
        
        nice_print("Caméra → F", "📸", Fore.CYAN)
        while True:
            if keyboard.is_pressed("f"):
                positions['camera'] = pyautogui.position()
                if self.config.sound_effects:
                    beep(1000, 100)
                nice_print("✓", "✓", Fore.GREEN)
                break
        time.sleep(position_delay)
        
        nice_print("Send to → F", "📤", Fore.CYAN)
        while True:
            if keyboard.is_pressed("f"):
                positions['send_to'] = pyautogui.position()
                if self.config.sound_effects:
                    beep(1200, 100)
                nice_print("✓", "✓", Fore.GREEN)
                break
        time.sleep(position_delay)
        
        nice_print("Shortcut → F", "⭐", Fore.CYAN)
        while True:
            if keyboard.is_pressed("f"):
                positions['shortcut'] = pyautogui.position()
                if self.config.sound_effects:
                    beep(1400, 100)
                nice_print("✓", "✓", Fore.GREEN)
                break
        time.sleep(position_delay)
        
        nice_print("PREMIER contact → F", "1️⃣", Fore.YELLOW)
        while True:
            if keyboard.is_pressed("f"):
                first_person = pyautogui.position()
                if self.config.sound_effects:
                    beep(1600, 150)
                nice_print("✓", "✓", Fore.GREEN)
                break
        time.sleep(position_delay)
        
        nice_print("Pixels entre contacts (60-80)?", "?", Fore.CYAN)
        try:
            vertical_spacing = int(input(f"{Fore.RED}> {Fore.WHITE}"))
        except:
            vertical_spacing = 70
        
        positions['people'] = []
        for i in range(num_people):
            x, y = first_person
            new_position = (x, y + (i * vertical_spacing))
            positions['people'].append(new_position)
        
        if self.config.sound_effects:
            beep(2000, 300)
        nice_print(f"✅ {num_people} OK!", "✓", Fore.GREEN)
        
        self.switch_to_camera = positions['camera']
        self.send_to = positions['send_to']
        self.shortcut = positions['shortcut']
        self.person_positions = positions['people']
        return positions

    def send_snap_turbo(self, started_time, num_people):
        if self.paused or self.in_burst_pause:
            return
            
        if self.goal and (self.sent_snaps * num_people) >= self.goal:
            if not self.goal_reached:
                self.goal_reached = True
                if self.config.sound_effects:
                    for _ in range(5):
                        beep(2000, 150)
                        time.sleep(0.1)
                nice_print(f"🎯 OBJECTIF: {self.goal:,}!", "🏆", Fore.GREEN)
                time.sleep(2)
            self.running = False
            return
        
        if self.config.burst_mode:
            if self.burst_counter >= self.config.burst_count:
                self.in_burst_pause = True
                nice_print(f"💥 Pause {self.config.burst_pause}s", "⏸", Fore.YELLOW)
                time.sleep(self.config.burst_pause)
                self.burst_counter = 0
                self.in_burst_pause = False
            
        if self.config.smart_pause:
            total_sent = self.sent_snaps * num_people
            if total_sent > 0 and total_sent % self.config.smart_pause_interval == 0:
                if self.smart_pause_counter != total_sent:
                    self.smart_pause_counter = total_sent
                    nice_print(f"🧠 Pause {self.config.smart_pause_duration}s", "⏸", Fore.CYAN)
                    time.sleep(self.config.smart_pause_duration)
            
        self.update_title(started_time, num_people)
        
        if self.config.ultra_speed:
            base_delay = 0.08
        elif self.config.ai_mode and self.config.ai_optimizer:
            base_delay = self.config.ai_optimizer.get_optimal_delay()
        else:
            if self.config.hyper_turbo:
                base_delay = 0.12
            elif self.config.turbo_mode:
                base_delay = 0.25
            else:
                base_delay = 0.4
        
        duration_move = 0.05 if self.config.ultra_speed else 0.1
        
        try:
            pyautogui.moveTo(self.switch_to_camera, duration=duration_move)
            if self.first_try:
                pyautogui.click()
                self.first_try = False
            
            if self.config.adaptive_mode:
                self.config.synchronizer.wait_smart('camera_to_photo', base_delay * 0.8)
            else:
                time.sleep(base_delay * 0.8)
            
            pyautogui.click()
            
            if self.config.adaptive_mode:
                self.config.synchronizer.wait_smart('photo_to_send', base_delay * 1.2)
            else:
                time.sleep(base_delay * 1.2)
            
            pyautogui.moveTo(self.send_to, duration=duration_move)
            pyautogui.click()
            
            if self.config.adaptive_mode:
                self.config.synchronizer.wait_smart('send_to_shortcut', base_delay * 0.7)
            else:
                time.sleep(base_delay * 0.7)
            
            pyautogui.moveTo(self.shortcut, duration=duration_move)
            pyautogui.click()
            
            if self.config.adaptive_mode:
                self.config.synchronizer.wait_smart('shortcut_to_contacts', base_delay * 0.6)
            else:
                time.sleep(base_delay * 0.6)
            
            for pos in self.person_positions:
                pyautogui.moveTo(pos, duration=duration_move * 0.7)
                pyautogui.click()
                
                if self.config.adaptive_mode:
                    self.config.synchronizer.wait_smart('contacts_to_send', base_delay * 0.35)
                else:
                    time.sleep(base_delay * 0.35)
            
            pyautogui.moveTo(self.send_to, duration=duration_move)
            pyautogui.click()
            
            if self.config.adaptive_mode:
                self.config.synchronizer.wait_smart('send_to_ready', base_delay * 1.0)
            else:
                time.sleep(base_delay * 1.0)
            
            self.sent_snaps += 1
            self.burst_counter += 1
            self.sync_failures = 0
            
            if self.config.adaptive_mode and self.sent_snaps % 10 == 0:
                self.config.adaptive_learning.save_learning()
            
            if self.config.ai_mode and self.config.ai_optimizer:
                elapsed = time.time() - started_time
                if elapsed > 0:
                    current_speed = (self.sent_snaps * num_people) / elapsed * 60
                    self.config.ai_optimizer.record_performance(current_speed, success=True)
            
        except Exception as e:
            self.sync_failures += 1
            if self.config.ai_mode and self.config.ai_optimizer:
                self.config.ai_optimizer.record_performance(0, success=False)
            
            if self.sync_failures > 3:
                nice_print("⚠️  Ralentissement...", "!", Fore.YELLOW)
                time.sleep(1)
                self.sync_failures = 0
        
        total = self.sent_snaps * num_people
        milestones = [100, 500, 1000, 5000, 10000]
        for m in milestones:
            if total >= m and m not in self.milestone_announced:
                self.milestone_announced.add(m)
                if self.config.sound_effects:
                    beep(1500, 500)
                nice_print(f"🎉 {m:,}!", "🏆", Fore.YELLOW)
                time.sleep(0.5)
        
        self.update_title(started_time, num_people)
    
    def update_title(self, started_time, num_people):
        now = time.time()
        elapsed = int(now - started_time)
        new_snaps = self.sent_snaps * num_people
        
        minutes = (elapsed % 3600) // 60
        seconds = elapsed % 60
        time_str = f"{minutes}m{seconds}s"
        snaps_per_min = (new_snaps / elapsed * 60) if elapsed > 0 else 0
        
        self.speed_samples.append(snaps_per_min)
        if len(self.speed_samples) > 10:
            self.speed_samples.pop(0)
        
        mode = "ADAPT🧠" if self.config.adaptive_mode else ("ULTRA⚡" if self.config.ultra_speed else "TURBO")
        if self.config.ai_mode:
            mode += "🤖"
        
        if self.goal:
            progress = (new_snaps / self.goal) * 100
            title(f"{mode} | {new_snaps:,}/{self.goal:,} ({progress:.0f}%) | ⚡{snaps_per_min:.0f}/min")
        else:
            title(f"{mode} | {new_snaps:,} | {time_str} | ⚡{snaps_per_min:.0f}/min")
        
        if not self.config.stealth_mode:
            clear()
            print(gradient_text(a_text))
            print(f"\n{Fore.CYAN}{'='*70}")
            
            if self.goal:
                progress = (new_snaps / self.goal) * 100
                remaining = self.goal - new_snaps
                print(f"{Fore.YELLOW}🎯 {mode}")
                print(f"{Fore.CYAN}{'='*70}")
                print(f"{Fore.GREEN}📨 {Fore.WHITE}{new_snaps:,}/{self.goal:,} ({progress:.1f}%)")
                bar_length = 50
                filled = int(progress / 2)
                bar = f"{Fore.WHITE}{'█' * filled}{Fore.LIGHTBLACK_EX}{'░' * (bar_length - filled)}"
                print(f"{Fore.GREEN}📊 {bar}")
                print(f"{Fore.GREEN}🎯 {Fore.WHITE}{remaining:,}")
                print(f"{Fore.GREEN}⏱️  {Fore.WHITE}{time_str}")
                print(f"{Fore.GREEN}⚡ {Fore.WHITE}{snaps_per_min:.0f}/min")
            else:
                print(f"{Fore.YELLOW}📊 {mode}")
                print(f"{Fore.CYAN}{'='*70}")
                print(f"{Fore.GREEN}📨 {Fore.WHITE}{new_snaps:,}")
                print(f"{Fore.GREEN}⏱️  {Fore.WHITE}{time_str}")
                print(f"{Fore.GREEN}⚡ {Fore.WHITE}{snaps_per_min:.0f}/min")
            
            if self.config.adaptive_mode and self.sent_snaps % 10 == 0:
                learning_stats = self.config.adaptive_learning.get_stats()
                if learning_stats['total_samples'] > 0:
                    print(f"{Fore.MAGENTA}🧠 Apprentissage: {Fore.WHITE}{learning_stats['actions_learned']}/6 actions apprises")
            
            if self.config.ai_mode and self.config.ai_optimizer and self.sent_snaps % 10 == 0:
                pred = self.config.ai_optimizer.get_prediction()
                if pred:
                    print(f"{Fore.CYAN}🤖 {Fore.WHITE}{pred['predicted_speed']:.0f}/min {pred['trend']}")
            
            print(f"{Fore.CYAN}{'='*70}")
            print(f"{Fore.YELLOW}💡 {Fore.RED}ESC{Fore.YELLOW}=Stop | {Fore.CYAN}P{Fore.YELLOW}=Pause")
            print(f"{Fore.CYAN}{'='*70}\n")

def settings_menu(config, stats):
    recommender = SmartRecommender(stats)
    
    while True:
        clear()
        print(gradient_text(a_text))
        
        recommendations = recommender.get_recommendations(config)
        if recommendations:
            print(f"\n{Fore.YELLOW}{'='*70}")
            print(f"{Fore.CYAN}💡 RECOMMANDATIONS")
            for rec in recommendations[:3]:
                print(f"{Fore.GREEN}• {rec['message']}")
            print(f"{Fore.YELLOW}{'='*70}")
        
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"{Fore.YELLOW}⚙️  PARAMÈTRES")
        print(f"{Fore.CYAN}{'='*70}")
        
        on = f"{Fore.GREEN}✓"
        off = f"{Fore.RED}✗"
        
        print(f"\n{Fore.MAGENTA}🧠 APPRENTISSAGE")
        print(f"{Fore.WHITE}[1] Mode Adaptatif: {on if config.adaptive_mode else off}")
        if config.adaptive_mode:
            learning_stats = config.adaptive_learning.get_stats()
            print(f"    {Fore.LIGHTBLACK_EX}↳ Apprend les temps de TON PC!")
            print(f"    {Fore.LIGHTBLACK_EX}↳ {learning_stats['actions_learned']}/6 actions apprises")
        
        print(f"\n{Fore.RED}⚡ VITESSE")
        print(f"{Fore.WHITE}[2] Ultra Speed: {on if config.ultra_speed else off}")
        print(f"{Fore.WHITE}[3] Mode IA: {on if config.ai_mode else off}")
        
        print(f"\n{Fore.CYAN}MODES")
        print(f"{Fore.WHITE}[4] Turbo: {on if config.turbo_mode else off}")
        print(f"{Fore.WHITE}[5] HYPER: {on if config.hyper_turbo else off}")
        print(f"{Fore.WHITE}[6] Burst: {on if config.burst_mode else off}")
        print(f"{Fore.WHITE}[7] Pause Smart: {on if config.smart_pause else off}")
        print(f"{Fore.WHITE}[8] Sons: {on if config.sound_effects else off}")
        
        print(f"\n{Fore.YELLOW}[9] Voir Apprentissage")
        print(f"{Fore.WHITE}[0] Retour")
        print(f"{Fore.CYAN}{'='*70}\n")
        
        try:
            choice = int(input(f"{Fore.RED}> {Fore.WHITE}"))
            if choice == 0:
                config.save_config()
                break
            elif choice == 1:
                config.adaptive_mode = not config.adaptive_mode
                if config.adaptive_mode:
                    nice_print("🧠 ADAPTATIF ON! Le bot apprend TON PC!", "✓", Fore.MAGENTA)
                    time.sleep(1)
            elif choice == 2:
                config.ultra_speed = not config.ultra_speed
                if config.ultra_speed:
                    nice_print("⚡ ULTRA SPEED!", "✓", Fore.RED)
                    time.sleep(1)
            elif choice == 3:
                config.ai_mode = not config.ai_mode
                if config.ai_mode:
                    config.ai_optimizer = AIOptimizer()
                    nice_print("🤖 IA ON!", "✓", Fore.GREEN)
                    time.sleep(1)
            elif choice == 4:
                config.turbo_mode = not config.turbo_mode
            elif choice == 5:
                config.hyper_turbo = not config.hyper_turbo
            elif choice == 6:
                config.burst_mode = not config.burst_mode
            elif choice == 7:
                config.smart_pause = not config.smart_pause
            elif choice == 8:
                config.sound_effects = not config.sound_effects
            elif choice == 9:
                stats = config.adaptive_learning.get_stats()
                print(f"\n{Fore.MAGENTA}{'='*70}")
                print(f"{Fore.YELLOW}🧠 APPRENTISSAGE ADAPTATIF")
                print(f"{Fore.MAGENTA}{'='*70}")
                print(f"{Fore.GREEN}Total échantillons: {Fore.WHITE}{stats['total_samples']}")
                print(f"{Fore.GREEN}Actions apprises: {Fore.WHITE}{stats['actions_learned']}/6")
                if stats['avg_delays']:
                    print(f"\n{Fore.CYAN}Délais optimaux appris:")
                    for action, delay in stats['avg_delays'].items():
                        print(f"{Fore.WHITE}  • {action}: {Fore.GREEN}{delay}")
                else:
                    print(f"\n{Fore.YELLOW}Aucune donnée encore - Lance une session!")
                print(f"{Fore.MAGENTA}{'='*70}\n")
                input(f"{Fore.YELLOW}ENTRÉE...{Fore.WHITE}")
        except:
            pass

def main():
    stats = Statistics()
    profile_manager = ProfileManager()
    config = BotConfig()
    
    clear()
    title(f"🚀 SnapBot ADAPTIVE v{version}")
    print(gradient_text(a_text))
    
    print(f"\n{Fore.CYAN}{'='*70}")
    nice_print("🚀 GO", "1", Fore.GREEN)
    nice_print("💾 Profils", "2", Fore.CYAN)
    nice_print("📊 Stats", "3", Fore.YELLOW)
    nice_print("⚙️  Config", "4", Fore.MAGENTA)
    nice_print("🚪 Quit", "0", Fore.RED)
    print(f"{Fore.CYAN}{'='*70}\n")
    
    try:
        option = int(input(f"{Fore.RED}> {Fore.WHITE}"))
    except:
        return main()
    
    if option == 1:
        try:
            num_people = int(input(f"\n{Fore.CYAN}Personnes: {Fore.WHITE}"))
            if num_people < 1:
                nice_print("Min 1!", "!", Fore.RED)
                time.sleep(1)
                return main()
        except:
            return main()
        
        goal = None
        use_goal = input(f"{Fore.CYAN}Objectif? (o/n): {Fore.WHITE}").lower()
        if use_goal == 'o':
            try:
                goal = int(input(f"{Fore.CYAN}Objectif: {Fore.WHITE}"))
                if goal >= 1:
                    nice_print(f"🎯 {goal:,}", "✓", Fore.GREEN)
            except:
                goal = None
        
        if config.ai_mode and config.ai_optimizer is None:
            config.ai_optimizer = AIOptimizer()
            nice_print("🤖 IA OK!", "✓", Fore.MAGENTA)
        
        obj = snap_bot(config, goal)
        positions = obj.get_positions_turbo(num_people)
        
        save = input(f"\n{Fore.CYAN}Sauver? (o/n): {Fore.WHITE}").lower()
        if save == 'o':
            name = input(f"{Fore.CYAN}Nom: {Fore.WHITE}")
            profile_manager.save_profile(name, positions, num_people)
        
        nice_print("✅ F = GO!", "✓", Fore.GREEN)
        while True:
            if keyboard.is_pressed("f"):
                if config.sound_effects:
                    beep(1500, 200)
                break
        
        threading.Thread(target=obj.emergency_stop_listener, daemon=True).start()
        started_time = time.time()
        
        try:
            while obj.running:
                if not obj.paused:
                    obj.send_snap_turbo(started_time, num_people)
                    stats.auto_backup()
                    delay = 0.8 if config.ultra_speed else (1.2 if config.hyper_turbo else 1.8)
                    time.sleep(delay)
                else:
                    time.sleep(0.5)
        except KeyboardInterrupt:
            pass
        finally:
            duration = time.time() - started_time
            total_snaps = obj.sent_snaps * num_people
            max_speed = max(obj.speed_samples) if obj.speed_samples else 0
            achievements = stats.check_achievements(total_snaps, max_speed)
            stats.update_session(total_snaps, duration, max_speed)
            
            if config.adaptive_mode:
                config.adaptive_learning.save_learning()
            
            clear()
            print(gradient_text(a_text))
            print(f"\n{Fore.CYAN}{'='*70}")
            print(f"{Fore.YELLOW}📊 RÉSUMÉ")
            print(f"{Fore.CYAN}{'='*70}")
            print(f"{Fore.GREEN}✅ {Fore.WHITE}{total_snaps:,}")
            print(f"{Fore.GREEN}⏱️  {Fore.WHITE}{int(duration//60)}m{int(duration%60)}s")
            avg = (total_snaps/duration*60) if duration > 0 else 0
            print(f"{Fore.GREEN}⚡ {Fore.WHITE}{avg:.0f}/min")
            print(f"{Fore.GREEN}🚀 Max: {Fore.WHITE}{max_speed:.0f}/min")
            
            if config.adaptive_mode:
                learning_stats = config.adaptive_learning.get_stats()
                print(f"\n{Fore.MAGENTA}🧠 APPRENTISSAGE")
                print(f"{Fore.CYAN}Échantillons: {Fore.WHITE}{learning_stats['total_samples']}")
                print(f"{Fore.CYAN}Appris: {Fore.WHITE}{learning_stats['actions_learned']}/6")
            
            if config.ai_mode and config.ai_optimizer:
                ai = config.ai_optimizer.get_stats()
                if ai:
                    print(f"\n{Fore.CYAN}🤖 IA")
                    print(f"{Fore.WHITE}Adapt: {ai['adaptations']} | Succès: {ai['success_rate']:.0f}%")
            
            if achievements:
                print(f"\n{Fore.YELLOW}🏆 {' '.join(achievements)}")
            
            print(f"{Fore.CYAN}{'='*70}\n")
            input(f"{Fore.YELLOW}ENTRÉE...{Fore.WHITE}")
        
        return main()
    
    elif option == 2:
        profile_manager.list_profiles()
        input(f"{Fore.YELLOW}ENTRÉE...{Fore.WHITE}")
        return main()
    
    elif option == 3:
        stats.display()
        input(f"{Fore.YELLOW}ENTRÉE...{Fore.WHITE}")
        return main()
    
    elif option == 4:
        settings_menu(config, stats)
        return main()
    
    elif option == 0:
        clear()
        print(gradient_text(a_text))
        print(f"\n{Fore.GREEN}Merci! 👋")
        stats.display()
        sys.exit(0)
    
    else:
        return main()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        clear()
        print(f"\n{Fore.RED}Interrompu{Fore.WHITE}")
        sys.exit(0)
    except Exception as e:
        clear()
        nice_print(f"Erreur: {str(e)}", "❌", Fore.RED)
        input(f"{Fore.YELLOW}ENTRÉE...{Fore.WHITE}")
        sys.exit(1)