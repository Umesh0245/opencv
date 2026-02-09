
import cv2
import numpy as np
import math
from collections import deque

class EnergyEffects:
    """Creates visual energy effects based on hand movements and gestures"""
    
    def __init__(self):
        self.energy_particles = []
        self.energy_level = 0
        self.max_energy = 100
        self.energy_color = (100, 200, 255)  # Light blue energy
        self.particle_trail = deque(maxlen=30)
        
    def calculate_hand_distance(self, left_hand_center, right_hand_center):
        """Calculate distance between two hands"""
        if left_hand_center is None or right_hand_center is None:
            return None
        
        distance = math.hypot(
            left_hand_center[0] - right_hand_center[0],
            left_hand_center[1] - right_hand_center[1]
        )
        return distance
    
    def get_hand_center(self, hand_landmarks, image_shape):
        """Get the center point of a hand"""
        if not hand_landmarks:
            return None
        
        h, w, c = image_shape
        x_coords = [lm.landmark[0].x * w for lm in [hand_landmarks]]
        y_coords = [lm.landmark[0].y * h for lm in [hand_landmarks]]
        
        # Use wrist (landmark 0) as center
        center_x = int(hand_landmarks.landmark[0].x * w)
        center_y = int(hand_landmarks.landmark[0].y * h)
        
        return (center_x, center_y)
    
    def create_energy_particle(self, x, y, target_x, target_y, color):
        """Create a single energy particle"""
        return {
            'x': x,
            'y': y,
            'target_x': target_x,
            'target_y': target_y,
            'life': 1.0,
            'size': np.random.randint(3, 8),
            'color': color,
            'speed': np.random.uniform(0.1, 0.3)
        }
    
    def update_particles(self):
        """Update all energy particles"""
        for particle in self.energy_particles[:]:
            # Move particle toward target
            dx = particle['target_x'] - particle['x']
            dy = particle['target_y'] - particle['y']
            
            particle['x'] += dx * particle['speed']
            particle['y'] += dy * particle['speed']
            
            # Decrease life
            particle['life'] -= 0.02
            
            # Remove dead particles
            if particle['life'] <= 0:
                self.energy_particles.remove(particle)
    
    def draw_energy_gathering(self, image, left_center, right_center, both_hands_open=False):
        """Draw energy gathering effect when hands are close"""
        if left_center is None or right_center is None:
            self.energy_level = max(0, self.energy_level - 2)
            return image
        
        distance = self.calculate_hand_distance(left_center, right_center)
        
        # Calculate midpoint between hands
        mid_x = (left_center[0] + right_center[0]) // 2
        mid_y = (left_center[1] + right_center[1]) // 2
        
        # Energy gathering threshold (hands getting closer)
        gathering_threshold = 200  # pixels
        
        if distance < gathering_threshold:
            # Increase energy as hands get closer
            energy_gain = (gathering_threshold - distance) / gathering_threshold * 5
            self.energy_level = min(self.max_energy, self.energy_level + energy_gain)
            
            # Create energy particles from both hands toward center
            if np.random.random() < 0.3:  # 30% chance each frame
                # Particles from left hand
                for _ in range(2):
                    offset_x = np.random.randint(-30, 30)
                    offset_y = np.random.randint(-30, 30)
                    particle = self.create_energy_particle(
                        left_center[0] + offset_x,
                        left_center[1] + offset_y,
                        mid_x, mid_y,
                        self.energy_color
                    )
                    self.energy_particles.append(particle)
                
                # Particles from right hand
                for _ in range(2):
                    offset_x = np.random.randint(-30, 30)
                    offset_y = np.random.randint(-30, 30)
                    particle = self.create_energy_particle(
                        right_center[0] + offset_x,
                        right_center[1] + offset_y,
                        mid_x, mid_y,
                        self.energy_color
                    )
                    self.energy_particles.append(particle)
            
            # Draw energy lines between hands
            line_color = (int(100 + self.energy_level), 
                         int(150 + self.energy_level), 
                         255)
            
            # Multiple energy lines for effect
            for i in range(3):
                offset = np.random.randint(-5, 5)
                cv2.line(image, 
                        (left_center[0], left_center[1] + offset),
                        (right_center[0], right_center[1] + offset),
                        line_color, 2, cv2.LINE_AA)
            
            # Draw energy orb at center
            orb_size = int(10 + (self.energy_level / self.max_energy) * 40)
            
            # Outer glow
            for i in range(3, 0, -1):
                alpha = 0.3 * (i / 3)
                glow_color = (int(line_color[0] * alpha),
                             int(line_color[1] * alpha),
                             int(line_color[2] * alpha))
                cv2.circle(image, (mid_x, mid_y), orb_size + i*10, glow_color, -1, cv2.LINE_AA)
            
            # Inner orb
            cv2.circle(image, (mid_x, mid_y), orb_size, (255, 255, 255), -1, cv2.LINE_AA)
            cv2.circle(image, (mid_x, mid_y), orb_size, line_color, 2, cv2.LINE_AA)
            
            # Energy level text
            energy_text = f"Energy: {int(self.energy_level)}%"
            cv2.putText(image, energy_text, (mid_x - 60, mid_y - orb_size - 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Full power effect
            if self.energy_level >= self.max_energy:
                cv2.putText(image, "FULL POWER!", (mid_x - 80, mid_y + orb_size + 40),
                           cv2.FONT_HERSHEY_DUPLEX, 1.0, (0, 255, 255), 3)
                
                # Extra particles when at full power
                for _ in range(5):
                    angle = np.random.uniform(0, 2 * np.pi)
                    radius = np.random.randint(50, 100)
                    start_x = mid_x + int(radius * np.cos(angle))
                    start_y = mid_y + int(radius * np.sin(angle))
                    
                    particle = self.create_energy_particle(
                        start_x, start_y, mid_x, mid_y,
                        (0, 255, 255)  # Cyan for full power
                    )
                    self.energy_particles.append(particle)
        else:
            # Hands apart - energy dissipates
            self.energy_level = max(0, self.energy_level - 1)
        
        # Update and draw all particles
        self.update_particles()
        for particle in self.energy_particles:
            alpha = particle['life']
            color = tuple([int(c * alpha) for c in particle['color']])
            size = int(particle['size'] * alpha)
            
            if size > 0:
                cv2.circle(image, 
                          (int(particle['x']), int(particle['y'])),
                          size, color, -1, cv2.LINE_AA)
        
        # Draw hand auras
        self.draw_hand_aura(image, left_center, (150, 200, 255))
        self.draw_hand_aura(image, right_center, (255, 200, 150))
        
        return image
    
    def draw_hand_aura(self, image, center, color):
        """Draw glowing aura around hand"""
        if center is None or self.energy_level < 10:
            return
        
        aura_size = int(30 + (self.energy_level / self.max_energy) * 20)
        
        # Multiple layers for glow effect
        for i in range(3, 0, -1):
            alpha = 0.2 * (i / 3) * (self.energy_level / self.max_energy)
            glow_color = (int(color[0] * alpha),
                         int(color[1] * alpha),
                         int(color[2] * alpha))
            cv2.circle(image, center, aura_size + i*8, glow_color, -1, cv2.LINE_AA)
    
    def draw_finger_energy_flow(self, image, hand_landmarks, image_shape, hand_label="Right"):
        """Draw energy flowing between fingers"""
        if not hand_landmarks or self.energy_level < 20:
            return image
        
        h, w, c = image_shape
        
        # Finger tip indices
        finger_tips = [4, 8, 12, 16, 20]  # Thumb, Index, Middle, Ring, Pinky
        
        # Get finger tip positions
        tips = []
        for tip_id in finger_tips:
            x = int(hand_landmarks.landmark[tip_id].x * w)
            y = int(hand_landmarks.landmark[tip_id].y * h)
            tips.append((x, y))
        
        # Draw energy arcs between adjacent fingers
        energy_color = (100, 200, 255) if hand_label == "Right" else (255, 200, 100)
        
        for i in range(len(tips) - 1):
            if np.random.random() < 0.5:  # Random arcs
                # Draw curved line
                start = tips[i]
                end = tips[i + 1]
                
                # Control point for curve
                mid_x = (start[0] + end[0]) // 2
                mid_y = (start[1] + end[1]) // 2 - 20
                
                # Draw bezier-like curve with multiple segments
                points = []
                for t in np.linspace(0, 1, 10):
                    # Quadratic bezier
                    x = int((1-t)**2 * start[0] + 2*(1-t)*t * mid_x + t**2 * end[0])
                    y = int((1-t)**2 * start[1] + 2*(1-t)*t * mid_y + t**2 * end[1])
                    points.append((x, y))
                
                # Draw the curve
                for j in range(len(points) - 1):
                    alpha = 0.5 + 0.5 * np.random.random()
                    color = tuple([int(c * alpha) for c in energy_color])
                    cv2.line(image, points[j], points[j+1], color, 1, cv2.LINE_AA)
        
        return image
    
    def reset(self):
        """Reset all energy effects"""
        self.energy_particles.clear()
        self.energy_level = 0
