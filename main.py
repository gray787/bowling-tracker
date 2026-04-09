import pygame
import sys
import asyncio  # CRITICAL for web hosting

# --- CONFIGURATION ---
WIDTH, HEIGHT = 1150, 750 
FPS = 60

THEME = {
    "bg": (10, 12, 18),
    "sidebar": (18, 22, 32),
    "surface": (30, 35, 50),
    "accent": (0, 255, 230), 
    "blue": (0, 110, 255),
    "gold": (255, 190, 0),
    "danger": (240, 60, 80),
    "text": (245, 245, 250),
    "text_dim": (120, 130, 150)
}

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Bowling Scorer")
clock = pygame.time.Clock()

# --- FONTS ---
def get_font(size, bold=False):
    return pygame.font.SysFont("Trebuchet MS", size, bold=bold)

F_XS, F_S, F_M, F_L, F_XL = get_font(14, True), get_font(18, True), get_font(28, True), get_font(50, True), get_font(100, True)

# --- LOGIC CLASSES ---
class BowlingPlayer:
    def __init__(self, name):
        self.name = name
        self.rolls = []

    def get_stats(self):
        frames, totals = [], []
        r, idx, acc = self.rolls, 0, 0
        for f in range(10):
            box = ["", "", ""] if f == 9 else ["", ""]
            try:
                if f < 9:
                    if r[idx] == 10: 
                        box[1] = "X"; acc += 10 + r[idx+1] + r[idx+2]
                        totals.append(acc); idx += 1
                    elif r[idx] + r[idx+1] == 10:
                        box[0], box[1] = (str(r[idx]) if r[idx]>0 else "-"), "/"
                        acc += 10 + r[idx+2]; totals.append(acc); idx += 2
                    else:
                        box[0], box[1] = (str(r[idx]) if r[idx]>0 else "-"), (str(r[idx+1]) if r[idx+1]>0 else "-")
                        acc += r[idx] + r[idx+1]; totals.append(acc); idx += 2
                else:
                    f10 = r[idx:idx+3]
                    for i, v in enumerate(f10):
                        if v == 10: box[i] = "X"
                        elif i > 0 and box[i-1] != "X" and r[idx+i-1] + v == 10: box[i] = "/"
                        else: box[i] = str(v) if v > 0 else "-"
                    if len(f10) >= 2:
                        if f10[0] + f10[1] < 10: acc += sum(f10[:2]); totals.append(acc)
                        elif len(f10) == 3: acc += sum(f10); totals.append(acc)
            except IndexError:
                curr = r[idx:]
                if f < 9 and curr:
                    if curr[0] == 10: box[1] = "X"
                    else: box[0] = str(curr[0])
                elif f == 9:
                    for i, v in enumerate(curr):
                        if v == 10: box[i] = "X"
                        elif i > 0 and box[i-1] != "X" and curr[i-1] + v == 10: box[i] = "/"
                        else: box[i] = str(v)
            frames.append(box)
        return frames, totals

class Application:
    def __init__(self):
        self.players = []
        self.active_idx = 0
        self.input_mode = "SCORE"
        self.name_buffer = ""

    def add_player(self, name):
        if name.strip():
            self.players.append(BowlingPlayer(name.strip()))
            self.name_buffer = ""
            self.input_mode = "SCORE"

    def handle_roll(self, val):
        if not self.players: return
        p = self.players[self.active_idx]
        _, totals_before = p.get_stats()
        p.rolls.append(val)
        _, totals_after = p.get_stats()
        
        frame_completed = len(totals_after) > len(totals_before)
        strike_thrown = (val == 10 and len(p.rolls) > 0 and (len(p.rolls) == 1 or len(totals_before) < 9))

        if (frame_completed or strike_thrown) and len(self.players) > 1:
            self.active_idx = (self.active_idx + 1) % len(self.players)

    def get_rem_pins(self):
        if not self.players: return 10
        p, r = self.players[self.active_idx], self.players[self.active_idx].rolls
        idx = 0
        for f in range(9):
            if idx >= len(r): return 10
            if r[idx] == 10: idx += 1
            else:
                idx += 1
                if idx >= len(r): return 10 - r[idx-1]
                idx += 1
        f10 = r[idx:]
        if not f10: return 10
        if len(f10) == 1: return 10 if f10[0] == 10 else 10 - f10[0]
        if len(f10) == 2: return 10 if (f10[1] == 10 or sum(f10) in [10, 20]) else 10 - f10[1]
        return 0

app = Application()

async def main(): # Changed to async
    while True:
        screen.fill(THEME["bg"])
        sb_w = 250
        pygame.draw.rect(screen, THEME["sidebar"], (0, 0, sb_w, HEIGHT))
        
        btn_add = pygame.Rect(20, 20, 210, 50)
        pygame.draw.rect(screen, THEME["blue"], btn_add, border_radius=10)
        screen.blit(F_S.render("+ ADD PLAYER", True, THEME["text"]), (65, 33))
        
        btn_restart = pygame.Rect(20, HEIGHT - 70, 210, 50)
        pygame.draw.rect(screen, THEME["danger"], btn_restart, border_radius=10)
        screen.blit(F_S.render("RESTART SESSION", True, THEME["text"]), (50, HEIGHT - 57))

        for i, p in enumerate(app.players):
            py = 90 + (i * 65)
            is_active = (i == app.active_idx)
            if is_active: pygame.draw.rect(screen, THEME["surface"], (10, py, 230, 55), border_radius=10)
            screen.blit(F_S.render(p.name[:12], True, THEME["accent"] if is_active else THEME["text_dim"]), (25, py + 18))
            _, t = p.get_stats()
            screen.blit(F_S.render(str(t[-1]) if t else "0", True, THEME["gold"]), (190, py + 18))

        if app.players:
            cur_p = app.players[app.active_idx]
            frames, totals = cur_p.get_stats()
            screen.blit(F_L.render(cur_p.name.upper(), True, THEME["text"]), (280, 30))
            screen.blit(F_XL.render(str(totals[-1]) if totals else "0", True, THEME["gold"]), (WIDTH - 220, 10))

            start_x, y_top, f_w = 280, 160, 78
            for i in range(10):
                w, x = (f_w if i < 9 else 120), start_x + (i * f_w)
                active_f = (i == len(totals))
                pygame.draw.rect(screen, THEME["surface"], (x, y_top, w, 140), border_radius=5)
                if active_f: pygame.draw.rect(screen, THEME["blue"], (x, y_top, w, 140), 2, border_radius=5)
                pygame.draw.rect(screen, THEME["blue"] if active_f else (25, 28, 40), (x, y_top, w, 25))
                screen.blit(F_XS.render(f"FRAME {i+1}", True, THEME["text"]), (x + 5, y_top + 5))
                rolls = frames[i]
                for r_idx, val in enumerate(rolls):
                    rw, rx = 24, x + w - (len(rolls)-r_idx)*rw
                    pygame.draw.rect(screen, THEME["bg"], (rx, y_top + 25, rw, 28), 1)
                    screen.blit(F_XS.render(val, True, THEME["accent"]), (rx+7, y_top+32))
                if i < len(totals): screen.blit(F_M.render(str(totals[i]), True, THEME["text"]), (x + w//2 - 15, y_top + 75))

            rem = app.get_rem_pins()
            pin_btns = []
            for i in range(11):
                row, col = i // 6, i % 6
                bx, by = 280 + (col * 100), 380 + (row * 105)
                p_rect = pygame.Rect(bx, by, 85, 95)
                is_on = (i <= rem)
                pygame.draw.rect(screen, THEME["blue"] if is_on else THEME["surface"], p_rect, border_radius=12)
                screen.blit(F_L.render(str(i), True, THEME["text"] if is_on else THEME["text_dim"]), (p_rect.centerx-14, p_rect.centery-25))
                pin_btns.append((p_rect, i, is_on))

        if app.input_mode == "NAME":
            s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA); s.fill((0,0,0,200)); screen.blit(s, (0,0))
            pygame.draw.rect(screen, THEME["surface"], (WIDTH//2-200, HEIGHT//2-60, 400, 120), border_radius=15)
            screen.blit(F_S.render("TYPE BOWLER NAME:", True, THEME["accent"]), (WIDTH//2-170, HEIGHT//2-40))
            screen.blit(F_M.render(app.name_buffer + "|", True, THEME["text"]), (WIDTH//2-170, HEIGHT//2))

        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if btn_add.collidepoint(event.pos): app.input_mode = "NAME"
                if btn_restart.collidepoint(event.pos): app.__init__()
                for i in range(len(app.players)):
                    if pygame.Rect(10, 90 + (i * 65), 230, 55).collidepoint(event.pos): app.active_idx = i
                if app.players and app.input_mode == "SCORE":
                    for rect, val, active in pin_btns:
                        if active and rect.collidepoint(event.pos): app.handle_roll(val)
            if event.type == pygame.KEYDOWN:
                if app.input_mode == "NAME":
                    if event.key == pygame.K_RETURN: app.add_player(app.name_buffer)
                    elif event.key == pygame.K_BACKSPACE: app.name_buffer = app.name_buffer[:-1]
                    else: app.name_buffer += event.unicode
                else:
                    if pygame.K_0 <= event.key <= pygame.K_9:
                        v = event.key - pygame.K_0
                        if v <= app.get_rem_pins(): app.handle_roll(v)
                    if event.key in [pygame.K_s, pygame.K_x] and 10 <= app.get_rem_pins(): app.handle_roll(10)
                    if event.key == pygame.K_BACKSPACE and app.players:
                        if app.players[app.active_idx].rolls: app.players[app.active_idx].rolls.pop()

        pygame.display.flip()
        await asyncio.sleep(0) # CRITICAL: Yield control to the browser
        clock.tick(FPS)

if __name__ == "__main__":
    asyncio.run(main()) # Start async