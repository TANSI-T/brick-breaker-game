import tkinter as tk
import random
import os

def clamp(val, min_val, max_val):
    return max(min_val, min(max_val, val))

class BrickBreaker:
    def __init__(self, root):
        self.root = root
        self.root.title("Brick Breaker - Aesthetic Edition")
        self.width = 800
        self.height = 600
        self.canvas = tk.Canvas(root, width=self.width, height=self.height, bg="#1e1e2f")
        self.canvas.pack()

        self.high_score_file = "high_score.txt"
        self.high_score = self.load_high_score()

        self.paddle_width = 120
        self.paddle_height = 15
        self.paddle_color = "#00bcd4"
        self.paddle_x = (self.width - self.paddle_width) / 2
        self.paddle_y = self.height - 50
        self.paddle_speed = 20
        self.paddle_shadow = self.canvas.create_rectangle(
            self.paddle_x+2, self.paddle_y+2,
            self.paddle_x + self.paddle_width+2, self.paddle_y + self.paddle_height+2,
            fill="#000000", width=0, outline="", stipple="gray12"
        )
        self.paddle = self.canvas.create_rectangle(
            self.paddle_x, self.paddle_y,
            self.paddle_x + self.paddle_width, self.paddle_y + self.paddle_height,
            fill=self.paddle_color, width=0, outline=""
        )

        self.ball_radius = 12
        self.ball_x = self.width / 2
        self.ball_y = self.height / 2
        self.ball_color = "#ff9800"
        self.ball = self.canvas.create_oval(
            self.ball_x - self.ball_radius, self.ball_y - self.ball_radius,
            self.ball_x + self.ball_radius, self.ball_y + self.ball_radius,
            fill=self.ball_color, width=0, outline=""
        )
        self.ball_speed_x = random.choice([-8, 8])
        self.ball_speed_y = -8

        self.brick_rows = 6
        self.brick_cols = 10
        self.brick_width = (self.width - (self.brick_cols + 1) * 5) / self.brick_cols
        self.brick_height = 25
        self.brick_colors = ["#ef5350", "#ab47bc", "#42a5f5", "#26a69a", "#ffee58", "#8d6e63"]
        self.bricks = []

        self.score = 0
        self.score_text = self.canvas.create_text(
          10, 10, anchor="nw", text="Score: 0", fill="white", font=("Arial", 20, "bold"))
        self.high_score_text = self.canvas.create_text(
            self.width - 10, 10, anchor="ne", text=f"High Score: {self.high_score}", fill="white", font=("Arial", 20, "bold"))
        self.game_over = False
        self.create_bricks()

        self.root.bind("<Left>", self.move_paddle_left)
        self.root.bind("<Right>", self.move_paddle_right)
        self.root.bind("<Escape>", lambda e: self.root.destroy())
        self.root.bind("r", self.restart_game)

        self.game_loop()

    def load_high_score(self):
        if os.path.exists(self.high_score_file):
            with open(self.high_score_file, "r") as f:
                return int(f.read().strip())
        return 0

    def save_high_score(self):
        with open(self.high_score_file, "w") as f:
            f.write(str(self.high_score))

    def create_bricks(self):
        self.bricks.clear()
        top_offset = 50
        for row in range(self.brick_rows):
            color = self.brick_colors[row % len(self.brick_colors)]
            for col in range(self.brick_cols):
                x1 = 5 + col * (self.brick_width + 5)
                y1 = top_offset + row * (self.brick_height + 5)
                x2 = x1 + self.brick_width
                y2 = y1 + self.brick_height
                brick = self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, width=0, outline="")
                self.bricks.append(brick)

    def move_paddle_left(self, event=None):
        if self.game_over:
            return
        pos = self.canvas.coords(self.paddle)
        if pos[0] > 0:
            self.canvas.move(self.paddle, -self.paddle_speed, 0)
            self.canvas.move(self.paddle_shadow, -self.paddle_speed, 0)

    def move_paddle_right(self, event=None):
        if self.game_over:
            return
        pos = self.canvas.coords(self.paddle)
        if pos[2] < self.width:
            self.canvas.move(self.paddle, self.paddle_speed, 0)
            self.canvas.move(self.paddle_shadow, self.paddle_speed, 0)

    def update_score(self, points):
        self.score += points
        self.canvas.itemconfigure(self.score_text, text=f"Score: {self.score}")
        if self.score > self.high_score:
            self.high_score = self.score
            self.canvas.itemconfigure(self.high_score_text, text=f"High Score: {self.high_score}")
            self.save_high_score()

    def restart_game(self, event=None):
        if not self.game_over:
            return
        self.game_over = False
        x = (self.width - self.paddle_width) / 2
        self.canvas.coords(self.paddle, x, self.paddle_y, x + self.paddle_width, self.paddle_y + self.paddle_height)
        self.canvas.coords(self.paddle_shadow, x+2, self.paddle_y+2, x + self.paddle_width+2, self.paddle_y + self.paddle_height+2)
        self.ball_x = self.width / 2
        self.ball_y = self.height / 2
        self.canvas.coords(self.ball,
            self.ball_x - self.ball_radius, self.ball_y - self.ball_radius,
            self.ball_x + self.ball_radius, self.ball_y + self.ball_radius)
        self.ball_speed_x = random.choice([-8, 8])
        self.ball_speed_y = -6
        self.score = 0
        self.update_score(0)
        for brick in self.bricks:
            self.canvas.delete(brick)
        self.create_bricks()
        self.canvas.delete("gameover_text")

    def game_loop(self):
        if not self.game_over:
            self.move_ball()
            self.check_collisions()
        self.root.after(16, self.game_loop)

    def move_ball(self):
        self.ball_x += self.ball_speed_x
        self.ball_y += self.ball_speed_y
        self.canvas.coords(
            self.ball,
            self.ball_x - self.ball_radius, self.ball_y - self.ball_radius,
            self.ball_x + self.ball_radius, self.ball_y + self.ball_radius
        )
        if self.ball_x - self.ball_radius <= 0:
            self.ball_speed_x = abs(self.ball_speed_x)
        if self.ball_x + self.ball_radius >= self.width:
            self.ball_speed_x = -abs(self.ball_speed_x)
        if self.ball_y - self.ball_radius <= 0:
            self.ball_speed_y = abs(self.ball_speed_y)
        if self.ball_y + self.ball_radius >= self.height:
            self.end_game("Game Over! Enter R to restart")

    def check_collisions(self):
        ball_coords = self.canvas.coords(self.ball)
        ball_x1, ball_y1, ball_x2, ball_y2 = ball_coords
        ball_center_x = (ball_x1 + ball_x2) / 2
        ball_center_y = (ball_y1 + ball_y2) / 2

        # Paddle collision
        paddle_coords = self.canvas.coords(self.paddle)
        if (paddle_coords[0] < ball_center_x < paddle_coords[2] and
            paddle_coords[1] < ball_center_y + self.ball_radius < paddle_coords[3]):
            self.ball_speed_y = -abs(self.ball_speed_y)

        # Brick collision
        for brick in self.bricks[:]:
            coords = self.canvas.coords(brick)
            if self.rect_overlap(ball_coords, coords):
                self.canvas.delete(brick)
                self.bricks.remove(brick)
                self.ball_speed_y *= -1
                self.update_score(10)
                break

        if not self.bricks:
            self.end_game("You Win!")

    def rect_overlap(self, a, b):
        return not (a[2] < b[0] or a[0] > b[2] or a[3] < b[1] or a[1] > b[3])

    def end_game(self, text):
        self.game_over = True
        self.canvas.create_text(
            self.width / 2, self.height / 2,
            text=text,
            fill="#ffffff",
            font=("Arial", 32, "bold"),
            tags="gameover_text"
        )

if __name__ == "__main__":
    root = tk.Tk()
    game = BrickBreaker(root)
    root.mainloop()