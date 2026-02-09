
import cv2
import numpy as np
import math
from collections import deque

class Visual3DEffects:
    """Creates 3D visual effects using OpenCV - no neural networks"""
    
    def __init__(self):
        self.rotation_angle = 0
        self.cube_vertices = self._create_cube()
        self.sphere_points = self._create_sphere()
        self.hand_trails = {'left': deque(maxlen=20), 'right': deque(maxlen=20)}
        self.connection_strength = 0
        
    def _create_cube(self):
        """Create 3D cube vertices"""
        size = 50
        vertices = np.array([
            [-size, -size, -size], [size, -size, -size],
            [size, size, -size], [-size, size, -size],
            [-size, -size, size], [size, -size, size],
            [size, size, size], [-size, size, size]
        ], dtype=np.float32)
        return vertices
    
    def _create_sphere(self):
        """Create 3D sphere points"""
        points = []
        for theta in np.linspace(0, np.pi, 15):
            for phi in np.linspace(0, 2*np.pi, 20):
                x = 30 * np.sin(theta) * np.cos(phi)
                y = 30 * np.sin(theta) * np.sin(phi)
                z = 30 * np.cos(theta)
                points.append([x, y, z])
        return np.array(points, dtype=np.float32)
    
    def _rotate_3d(self, points, angle_x, angle_y, angle_z):
        """Rotate 3D points"""
        # Rotation matrices
        rx = np.array([
            [1, 0, 0],
            [0, np.cos(angle_x), -np.sin(angle_x)],
            [0, np.sin(angle_x), np.cos(angle_x)]
        ])
        
        ry = np.array([
            [np.cos(angle_y), 0, np.sin(angle_y)],
            [0, 1, 0],
            [-np.sin(angle_y), 0, np.cos(angle_y)]
        ])
        
        rz = np.array([
            [np.cos(angle_z), -np.sin(angle_z), 0],
            [np.sin(angle_z), np.cos(angle_z), 0],
            [0, 0, 1]
        ])
        
        # Apply rotations
        rotation = rz @ ry @ rx
        return points @ rotation.T
    
    def _project_3d_to_2d(self, points, center, scale=1.0):
        """Project 3D points to 2D screen"""
        # Simple perspective projection
        focal_length = 500
        projected = []
        
        for point in points:
            x, y, z = point
            # Perspective division
            factor = focal_length / (focal_length + z)
            x_2d = int(center[0] + x * factor * scale)
            y_2d = int(center[1] + y * factor * scale)
            projected.append((x_2d, y_2d, z))
        
        return projected
    
    def draw_rotating_cube(self, image, center, color=(0, 255, 255), scale=1.0):
        """Draw a rotating 3D wireframe cube"""
        # Rotate cube
        rotated = self._rotate_3d(
            self.cube_vertices,
            self.rotation_angle * 0.5,
            self.rotation_angle,
            self.rotation_angle * 0.7
        )
        
        # Project to 2D
        projected = self._project_3d_to_2d(rotated, center, scale)
        
        # Draw edges
        edges = [
            (0,1), (1,2), (2,3), (3,0),  # Back face
            (4,5), (5,6), (6,7), (7,4),  # Front face
            (0,4), (1,5), (2,6), (3,7)   # Connecting edges
        ]
        
        for edge in edges:
            p1 = projected[edge[0]]
            p2 = projected[edge[1]]
            
            # Depth-based color intensity
            z_avg = (p1[2] + p2[2]) / 2
            intensity = max(0.3, min(1.0, (z_avg + 100) / 200))
            edge_color = tuple([int(c * intensity) for c in color])
            
            cv2.line(image, (p1[0], p1[1]), (p2[0], p2[1]), edge_color, 2, cv2.LINE_AA)
        
        # Draw vertices
        for point in projected:
            z_depth = point[2]
            size = max(2, int(5 - z_depth / 50))
            cv2.circle(image, (point[0], point[1]), size, (255, 255, 255), -1, cv2.LINE_AA)
        
        return image
    
    def draw_rotating_sphere(self, image, center, color=(255, 100, 255), scale=1.0):
        """Draw a rotating 3D sphere with wireframe"""
        # Rotate sphere
        rotated = self._rotate_3d(
            self.sphere_points,
            self.rotation_angle * 0.3,
            self.rotation_angle * 0.8,
            self.rotation_angle * 0.5
        )
        
        # Project to 2D
        projected = self._project_3d_to_2d(rotated, center, scale)
        
        # Sort by depth for proper rendering
        sorted_points = sorted(projected, key=lambda p: p[2])
        
        # Draw points with depth-based size and color
        for point in sorted_points:
            z_depth = point[2]
            # Size based on depth
            size = max(1, int(4 - z_depth / 30))
            # Color intensity based on depth
            intensity = max(0.3, min(1.0, (z_depth + 100) / 200))
            point_color = tuple([int(c * intensity) for c in color])
            
            cv2.circle(image, (point[0], point[1]), size, point_color, -1, cv2.LINE_AA)
        
        return image
    
    def draw_3d_hand_trail(self, image, hand_center, hand_label='right'):
        """Draw 3D trail behind hand movement"""
        if hand_center is None:
            return image
        
        # Add current position to trail
        self.hand_trails[hand_label].append(hand_center)
        
        # Draw trail with fading effect
        trail = list(self.hand_trails[hand_label])
        num_points = len(trail)
        
        if num_points < 2:
            return image
        
        for i in range(num_points - 1):
            # Fade factor
            alpha = (i + 1) / num_points
            
            # Trail color based on hand
            if hand_label == 'right':
                color = (int(255 * alpha), int(100 * alpha), int(50 * alpha))
            else:
                color = (int(50 * alpha), int(100 * alpha), int(255 * alpha))
            
            # Line thickness decreases along trail
            thickness = max(1, int(5 * alpha))
            
            cv2.line(image, trail[i], trail[i+1], color, thickness, cv2.LINE_AA)
        
        return image
    
    def draw_connecting_helix(self, image, point1, point2, color=(100, 255, 200)):
        """Draw a 3D helix connecting two points"""
        if point1 is None or point2 is None:
            return image
        
        # Calculate distance
        distance = math.hypot(point1[0] - point2[0], point1[1] - point2[1])
        
        if distance > 400:  # Too far apart
            return image
        
        # Number of helix turns based on distance
        num_turns = max(2, int(distance / 100))
        num_points = num_turns * 20
        
        # Create helix points
        helix_points = []
        for i in range(num_points):
            t = i / num_points
            
            # Linear interpolation between points
            x = int(point1[0] + (point2[0] - point1[0]) * t)
            y = int(point1[1] + (point2[1] - point1[1]) * t)
            
            # Helix offset
            angle = t * num_turns * 2 * np.pi + self.rotation_angle
            radius = 20 * (1 - abs(t - 0.5) * 2)  # Thicker in middle
            
            # Perpendicular offset
            dx = point2[1] - point1[1]
            dy = point1[0] - point2[0]
            length = math.hypot(dx, dy)
            
            if length > 0:
                dx /= length
                dy /= length
                
                offset_x = int(radius * np.cos(angle) * dx)
                offset_y = int(radius * np.cos(angle) * dy)
                
                x += offset_x
                y += offset_y
            
            helix_points.append((x, y, t))
        
        # Draw helix
        for i in range(len(helix_points) - 1):
            p1 = helix_points[i]
            p2 = helix_points[i + 1]
            
            # Color intensity based on position
            intensity = 0.5 + 0.5 * np.sin(p1[2] * num_turns * 2 * np.pi)
            line_color = tuple([int(c * intensity) for c in color])
            
            cv2.line(image, (p1[0], p1[1]), (p2[0], p2[1]), line_color, 2, cv2.LINE_AA)
        
        return image
    
    def draw_3d_grid(self, image, center, size=200, color=(100, 100, 100)):
        """Draw a 3D grid plane"""
        grid_points = []
        spacing = 40
        
        # Create grid
        for x in range(-size, size + spacing, spacing):
            for z in range(-size, size + spacing, spacing):
                grid_points.append([x, 0, z])
        
        grid_array = np.array(grid_points, dtype=np.float32)
        
        # Rotate grid
        rotated = self._rotate_3d(
            grid_array,
            np.pi / 6,  # Tilt forward
            self.rotation_angle * 0.2,
            0
        )
        
        # Project
        projected = self._project_3d_to_2d(rotated, center, scale=0.5)
        
        # Draw grid points
        for point in projected:
            if point[2] > -100:  # Only draw visible points
                intensity = max(0.2, min(0.8, (point[2] + 100) / 200))
                point_color = tuple([int(c * intensity) for c in color])
                cv2.circle(image, (point[0], point[1]), 1, point_color, -1)
        
        return image
    
    def draw_hand_3d_marker(self, image, hand_center, hand_landmarks, image_shape, hand_label='right'):
        """Draw 3D coordinate system at hand"""
        if hand_center is None or hand_landmarks is None:
            return image
        
        h, w, c = image_shape
        
        # Create 3D axes
        axes_length = 60
        axes = np.array([
            [0, 0, 0],
            [axes_length, 0, 0],  # X axis
            [0, axes_length, 0],  # Y axis
            [0, 0, axes_length]   # Z axis
        ], dtype=np.float32)
        
        # Rotate axes
        rotated = self._rotate_3d(
            axes,
            self.rotation_angle * 0.5,
            self.rotation_angle,
            0
        )
        
        # Project
        projected = self._project_3d_to_2d(rotated, hand_center, scale=1.0)
        
        # Draw axes
        origin = projected[0]
        
        # X axis (Red)
        cv2.arrowedLine(image, (origin[0], origin[1]), (projected[1][0], projected[1][1]),
                       (0, 0, 255), 2, cv2.LINE_AA, tipLength=0.3)
        
        # Y axis (Green)
        cv2.arrowedLine(image, (origin[0], origin[1]), (projected[2][0], projected[2][1]),
                       (0, 255, 0), 2, cv2.LINE_AA, tipLength=0.3)
        
        # Z axis (Blue)
        cv2.arrowedLine(image, (origin[0], origin[1]), (projected[3][0], projected[3][1]),
                       (255, 0, 0), 2, cv2.LINE_AA, tipLength=0.3)
        
        return image
    
    def update(self):
        """Update animation state"""
        self.rotation_angle += 0.05
        if self.rotation_angle > 2 * np.pi:
            self.rotation_angle -= 2 * np.pi
    
    def draw_all_effects(self, image, left_hand_center, right_hand_center, 
                        left_hand_landmarks=None, right_hand_landmarks=None, image_shape=None):
        """Draw all 3D effects"""
        self.update()
        
        # Draw hand trails
        image = self.draw_3d_hand_trail(image, left_hand_center, 'left')
        image = self.draw_3d_hand_trail(image, right_hand_center, 'right')
        
        # Draw connecting helix if both hands present
        if left_hand_center and right_hand_center:
            image = self.draw_connecting_helix(image, left_hand_center, right_hand_center)
            
            # Draw rotating objects at midpoint
            mid_x = (left_hand_center[0] + right_hand_center[0]) // 2
            mid_y = (left_hand_center[1] + right_hand_center[1]) // 2
            
            # Distance-based scale
            distance = math.hypot(
                left_hand_center[0] - right_hand_center[0],
                left_hand_center[1] - right_hand_center[1]
            )
            scale = max(0.5, min(2.0, (400 - distance) / 200))
            
            # Draw rotating cube
            image = self.draw_rotating_cube(image, (mid_x, mid_y), (0, 255, 255), scale)
            
            # Draw rotating sphere around it
            image = self.draw_rotating_sphere(image, (mid_x, mid_y), (255, 100, 255), scale * 1.5)
        
        # Draw 3D markers at hands
        if left_hand_center and left_hand_landmarks and image_shape:
            image = self.draw_hand_3d_marker(image, left_hand_center, left_hand_landmarks, image_shape, 'left')
        
        if right_hand_center and right_hand_landmarks and image_shape:
            image = self.draw_hand_3d_marker(image, right_hand_center, right_hand_landmarks, image_shape, 'right')
        
        return image
