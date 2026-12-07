"""Minijuego técnico original para verificar entrada, pantalla y regreso al selector."""
import pygame
pygame.init()
screen = pygame.display.set_mode((0,0),pygame.FULLSCREEN)
clock=pygame.time.Clock()
w,h=screen.get_size()
x,y=w//2,h//2
shots=[]
while True:
    for event in pygame.event.get():
        if event.type==pygame.QUIT or (event.type==pygame.KEYDOWN and event.key==pygame.K_ESCAPE):
            pygame.quit(); raise SystemExit(0)
        if event.type==pygame.KEYDOWN and event.key==pygame.K_SPACE:
            shots.append([x,y-20])
    keys=pygame.key.get_pressed()
    x=max(15,min(w-15,x+5*(keys[pygame.K_RIGHT]-keys[pygame.K_LEFT])))
    y=max(20,min(h-15,y+5*(keys[pygame.K_DOWN]-keys[pygame.K_UP])))
    shots=[(xx,yy-13) for xx,yy in shots if yy>0]
    screen.fill((3,8,22))
    for xx,yy in shots:pygame.draw.line(screen,(255,130,75),(xx,yy),(xx,yy-11),3)
    pygame.draw.polygon(screen,(70,220,250),[(x,y-25),(x-18,y+17),(x,y+9),(x+18,y+17)])
    font=pygame.font.SysFont(None,28)
    screen.blit(font.render('PRUEBA TÉCNICA · CURSORES MOVER · ESPACIO DISPARAR · ESC VOLVER',True,(180,200,220)),(20,25))
    pygame.display.flip()
    clock.tick(60)
