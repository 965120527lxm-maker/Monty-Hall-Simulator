# main.py
import pygame
import random

# Mode
WIDTH, HEIGHT = 900, 520
DOOR_Y = 160
MODE_PERSONAL = "personal"
MODE_STRATEGY = "strategy"
# Strategy
STRAT_STAY = "stay"
STRAT_SWITCH = "switch"
STRAT_RANDOM = "random"
# 进阶：STRAT_P = "p_switch"  # 以概率p换门


class MontyHall:
    def __init__(self, n_doors=3):
        self.n = n_doors
        self.reset_round()
        self.stay_wins = 0
        self.switch_wins = 0
        self.stay_plays = 0
        self.switch_plays = 0

    def reset_round(self):
        self.car = random.randrange(self.n)
        self.player_choice = None
        self.opened = set()
        self.phase = "choose"  # choose -> offer -> reveal
        self.result = None
        self.last_strategy = None

    def host_open(self):
        # open n-2 goat doors, keep player's door and one other door closed
        remaining = [i for i in range(self.n) if i != self.player_choice]
        goat_doors = [i for i in remaining if i != self.car]
        while len(self.opened) < self.n - 2:
            d = random.choice(goat_doors)
            goat_doors.remove(d)
            self.opened.add(d)

    def get_switch_target(self):
        # the only unopened door besides player's choice
        for i in range(self.n):
            if i != self.player_choice and i not in self.opened:
                return i
        return None

    def finalize(self, do_switch: bool):
        if self.phase != "offer":
            return
        self.last_strategy = "switch" if do_switch else "stay"
        final_choice = self.get_switch_target() if do_switch else self.player_choice
        win = (final_choice == self.car)
        self.result = win
        self.phase = "reveal"

        # statistics
        if do_switch:
            self.switch_plays += 1
            if win:
                self.switch_wins += 1
        else:
            self.stay_plays += 1
            if win:
                self.stay_wins += 1

    def autoplay_one_round(self, strategy: str):
        # start A new round
        self.reset_round()

        # auto select a random door
        self.player_choice = random.randrange(self.n)

        # 主持人开羊门
        self.host_open()

        # 决策：换 or 不换
        if strategy == "stay":
            do_switch = False
        elif strategy == "switch":
            do_switch = True
        elif strategy == "random":
            do_switch = random.choice([False, True])
        else:
            do_switch = True  # 默认：换门

        # 结算
        self.phase = "offer"
        self.finalize(do_switch=do_switch)

class Button:
    def __init__(self, text, on_click=None, *, enabled=True, visible=True):
        self.text = text
        self.on_click = on_click
        self.enabled = enabled
        self.visible = visible

        self.rect = pygame.Rect(0, 0, 0, 0)  # 由布局器赋值
        self.active = False  # 用来显示选中状态（比如当前模式/当前策略）

    def set_rect(self, rect: pygame.Rect):
        self.rect = rect

    def hit_test(self, pos):
        return self.visible and self.enabled and self.rect.collidepoint(pos)

    def handle_event(self, ev):
        if not (self.visible and self.enabled):
            return
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            if self.rect.collidepoint(ev.pos):
                if self.on_click:
                    self.on_click()

    def draw(self, screen, font, *, hover_pos=None):
        if not self.visible:
            return

        hovered = hover_pos is not None and self.rect.collidepoint(hover_pos)
        # 颜色尽量简单：不写死主题也行，这里用灰度
        bg = (245, 245, 245) if hovered else (230, 230, 230)
        if not self.enabled:
            bg = (210, 210, 210)

        pygame.draw.rect(screen, bg, self.rect, border_radius=10)

        border_w = 3 if self.active else 2
        border_color = (60, 60, 60) if self.enabled else (120, 120, 120)
        pygame.draw.rect(screen, border_color, self.rect, border_w, border_radius=10)

        # 文本居中
        txt = font.render(self.text, True, (20, 20, 20))
        screen.blit(txt, txt.get_rect(center=self.rect.center))

class UIColumn:
    def __init__(self,x,y,width,*,item_h=44,gap=10,padding=0):
        self.x=x
        self.y=y
        self.width = width
        self.item_h = item_h
        self.gap = gap
        self.padding = padding

        self.items=[] # button or "spacer"

    
    def add_button(self,btn:Button): # if add, add to item list , collectively draw them all.
        self.items.append(btn)
        return btn
    
    def add_spacer(self, h=12):
        self.items.append(("spacer",h))

    def layout(self):
        cy=self.y+self.padding # pos of cursor
        for it in self.items:
            # if is spacer and def clearly
            if isinstance(it,tuple) and it[0]=="spacer":
                cy+=it[1]
                continue
            btn=it
            if not btn.visible:
                continue

            btn.set_rect(pygame.Rect(self.x,cy,self.width,self.item_h))
            cy +=self.item_h +self.gap

    def handle_event(self,ev):
        for it in self.items:
            if isinstance(it,Button):
                it.handle_event(ev)
    def draw(self, screen ,font):
        hover_pos =pygame.mouse.get_pos()
        for it in self.items:
            if isinstance(it,Button):
                it.draw(screen,font,hover_pos= hover_pos)
        
    

            
                



def draw_btn(screen, rect, text, active=False, hovered=False):
    bg = (230,230,230)
    if hovered: bg = (245,245,245)
    pygame.draw.rect(screen, bg, rect, border_radius=10)
    pygame.draw.rect(screen, (80,80,80), rect, 3 if active else 2, border_radius=10)
    # 文字
    font = pygame.font.SysFont("arial", 20)
    img = font.render(text, True, (20,20,20))
    screen.blit(img, img.get_rect(center=rect.center))

def draw_text(screen, text, x, y, size=24):
    font = pygame.font.SysFont("arial", size)
    img = font.render(text, True, (20, 20, 20))
    screen.blit(img, (x, y))

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Monty Hall Mini Game")
    clock = pygame.time.Clock()

    font = pygame.font.SysFont("arial",20)

    # UI state
    mode=MODE_PERSONAL
    
    game = MontyHall(n_doors=3)
    mode = MODE_PERSONAL

    sim_running = False
    sim_strategy = STRAT_SWITCH
    sim_target = 0       # 目标要跑多少局
    sim_done = 0         # 已经跑了多少局
    sim_batch = 200      # 每帧跑多少局（可调）

    # 用来画曲线：每隔一段记录一次
    stay_hist = []
    switch_hist = []
    step_hist = []
    record_every = 100
    
    # for format
    sidebar=UIColumn(x=650,y=40,width=210,item_h=44,gap=10,padding=0) 
    def update_ui_state():
        btn_personal.active = (mode ==MODE_PERSONAL)
        btn_strategy.active = (mode ==MODE_STRATEGY)

        sim_visible = (mode == MODE_STRATEGY)
        for b in [btn_start,btn_pause,btn_s_stay,btn_s_switch,btn_s_rand,
                  btn_add100, btn_add1k,btn_add10k,btn_reset]:
            b.visible = sim_visible

        btn_s_stay.active = (sim_strategy == STRAT_STAY)
        btn_s_switch.active=(sim_strategy == STRAT_SWITCH)
        btn_s_rand.active=(sim_strategy == STRAT_RANDOM)

        btn_start.enabled = sim_visible and (not sim_running)
        btn_pause.enabled = sim_visible and sim_running

        sidebar.layout()
    
    # set on_button_down 
    def set_mode_personal():
        nonlocal mode, sim_running
        mode = MODE_PERSONAL
        sim_running=False
        update_ui_state()

    def set_mode_strategy():
        nonlocal mode, sim_running
        mode = MODE_STRATEGY
        sim_running=True
        update_ui_state()

    def sim_start():
        nonlocal sim_running, sim_target,sim_done
        sim_running=True
        if sim_running == True:
            sim_target = sim_done +1000
        update_ui_state()
    
    def sim_pause():
        nonlocal sim_running
        sim_running = False
        update_ui_state()
    
    def set_strat(s):
        nonlocal sim_strategy
        sim_strategy = s
        update_ui_state()

    def add_trails(k):
        nonlocal sim_target
        sim_target +=k
        update_ui_state()

    def reset_sim():
        nonlocal sim_running, sim_target,sim_done,sim_strategy
        sim_running =False
        sim_target = 0
        sim_done=0

        stay_hist.clear();switch_hist.clear();step_hist.clear()

        # if clear calc, to reset the win_rate
        game.stay_wins = game.switch_wins=0
        game.stay_plays = game.switch_plays=0
        update_ui_state()

    # Draw Button, on 布局器
    btn_personal = sidebar.add_button(Button("Personal",set_mode_personal))
    btn_strategy = sidebar.add_button(Button("Sim", set_mode_strategy))
    sidebar.add_spacer(10)

    btn_start=sidebar.add_button(Button("Start",sim_start))
    btn_pause=sidebar.add_button(Button("Pause",sim_pause))
    sidebar.add_spacer(10)

    btn_s_stay = sidebar.add_button(Button("Never Switch",lambda: set_strat(STRAT_STAY)))
    btn_s_switch = sidebar.add_button(Button("Always Switch",lambda: set_strat(STRAT_SWITCH)))
    btn_s_rand = sidebar.add_button(Button("Random",lambda:set_mode_strategy(STRAT_RANDOM)))
    sidebar.add_spacer(10)

    btn_add100 = sidebar.add_button(Button("+100",lambda:add_trails(100)))
    btn_add1k = sidebar.add_button(Button("+1k",lambda:add_trails(1000)))
    btn_add10k = sidebar.add_button(Button("+10k",lambda:add_trails(10000)))    
    sidebar.add_spacer(10)
    
    btn_reset=sidebar.add_button(Button("Reset",reset_sim))
    
    
    update_ui_state()

    # door layout
    def make_door_rects(n,area_rect,door_h=240,gap=20):
        # 在area_rect内水平排列n个门,宽度自动. 
        total_gap=gap*(n-1)
        door_w=(area_rect.width-total_gap)//n
        y=area_rect.y
        rects=[]
        for i in range(n):
            x=area_rect.x+i*(door_w + gap)
            rects.append(pygame.rect(x,y,door_w,door_h))
        return rects


    door_w, door_h, gap = 160, 240, 40
    start_x = 80
    door_rects = []
    for i in range(game.n):
        x = start_x + i * (door_w + gap)
        door_rects.append(pygame.Rect(x, DOOR_Y, door_w, door_h))
    # make_door_rects(n=game.n,area_rect=)

    running = True
    while running:
        # input()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            # handle event
            sidebar.handle_event(ev) # unified hand over to UI    
        
        # update
        if mode==MODE_STRATEGY and sim_running:
            remaining=sim_target - sim_done
            k = min(sim_batch, remaining)
            for _ in range(k):
                game.autoplay_one_round(sim_strategy)
                sim_done+=1

                # every record_every 局记录一次, 做折线图
                if sim_done%record_every==0:
                    stay_rate = (game.stay_wins / game.stay_plays) if game.stay_plays else 0.0
                    switch_rate=(game.switch_wins / game.switch_plays) if game.switch_plays else 0.0
                    step_hist.append(sim_done)
                    stay_hist.append(stay_rate)
                    switch_hist.append(switch_rate)
            
            if sim_done>=sim_target:
                sim_running = False
            

        # draw
        screen.fill((245, 245, 245))
        draw_text(screen, "Choose a door, host opens goats, then decide stay/switch.", 30, 20, 24)
        
        mx, my = pygame.mouse.get_pos()
        draw_btn(screen, personal_btn, "Personal Mode", active=(mode==MODE_PERSONAL), hovered=personal_btn.collidepoint(mx,my))
        draw_btn(screen, strategy_btn, "Strategy Sim Mode", active=(mode==MODE_STRATEGY), hovered=strategy_btn.collidepoint(mx,my))

        if mode == MODE_STRATEGY:
            sidebar.draw(screen,font)
        
        # doors
        for i, r in enumerate(door_rects):
            is_open = (i in game.opened)
            color = (180, 180, 180) if is_open else (210, 170, 90)
            pygame.draw.rect(screen, color, r, border_radius=12)
            pygame.draw.rect(screen, (60, 60, 60), r, 3, border_radius=12)

            label = f"Door {i+1}"
            draw_text(screen, label, r.x + 40, r.y + 10, 22)

            if is_open:
                draw_text(screen, "GOAT", r.x + 50, r.y + 120, 28)

            if game.player_choice == i and game.phase in ("offer", "reveal"):
                pygame.draw.rect(screen, (80, 140, 255), r.inflate(10, 10), 4, border_radius=12)

            if game.phase == "reveal" and i not in game.opened:
                if i == game.car:
                    draw_text(screen, "CAR", r.x + 55, r.y + 120, 28)

        # buttons
        pygame.draw.rect(screen, (230, 230, 230), stay_btn, border_radius=10)
        pygame.draw.rect(screen, (230, 230, 230), switch_btn, border_radius=10)
        pygame.draw.rect(screen, (230, 230, 230), reset_btn, border_radius=10)
        pygame.draw.rect(screen, (80, 80, 80), stay_btn, 2, border_radius=10)
        pygame.draw.rect(screen, (80, 80, 80), switch_btn, 2, border_radius=10)
        pygame.draw.rect(screen, (80, 80, 80), reset_btn, 2, border_radius=10)
            

        draw_text(screen, "STAY", stay_btn.x + 70, stay_btn.y + 12, 24)
        draw_text(screen, "SWITCH", switch_btn.x + 60, switch_btn.y + 12, 24)
        draw_text(screen, "NEW ROUND", reset_btn.x + 35, reset_btn.y + 12, 24)

        # stats
        stay_rate = (game.stay_wins / game.stay_plays) if game.stay_plays else 0.0
        switch_rate = (game.switch_wins / game.switch_plays) if game.switch_plays else 0.0
        draw_text(screen, f"Stay:   {game.stay_wins}/{game.stay_plays}  ({stay_rate:.3f})", 610, 330, 22)
        draw_text(screen, f"Switch: {game.switch_wins}/{game.switch_plays}  ({switch_rate:.3f})", 610, 360, 22)

        # simple bar visualization
        bar_x, bar_y = 610, 410
        pygame.draw.rect(screen, (220, 220, 220), (bar_x, bar_y, 260, 18), border_radius=9)
        pygame.draw.rect(screen, (220, 220, 220), (bar_x, bar_y + 30, 260, 18), border_radius=9)
        pygame.draw.rect(screen, (90, 160, 255), (bar_x, bar_y, int(260 * stay_rate), 18), border_radius=9)
        pygame.draw.rect(screen, (255, 160, 90), (bar_x, bar_y + 30, int(260 * switch_rate), 18), border_radius=9)
        draw_text(screen, "Stay rate", bar_x, bar_y - 22, 18)
        draw_text(screen, "Switch rate", bar_x, bar_y + 8, 18)

        if game.phase == "reveal":
            msg = "WIN!" if game.result else "LOSE!"
            draw_text(screen, f"Result: {msg}  (strategy: {game.last_strategy})", 30, 80, 28)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    main()
