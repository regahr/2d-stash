from dataclasses import replace
from light import Light
from scene import Theme
GOLD = Theme(L=Light(key='#ffd28a', amb='#6a3a52', gain=1.08, fill=.5, bleach=.08, rim='#ffe9b8', to=(-.85, .52)),
  sky=[(0, '#6b4a86'), (.42, '#d9746a'), (.68, '#ffab5e'), (1, '#ffd98e')], wall=[(0, '#38202e'), (.3, '#74393a'), (.55, '#a05636'), (.78, '#5a2e34'), (1, '#2e1826')])
JUDGE = replace(GOLD, L=Light(key='#ffcf86', amb='#2c2a5c', gain=1.06, fill=.42, bleach=.06, rim='#ffe2a0', to=(.85, .52)),
  sky=[(0, '#0e1638'), (.4, '#1c2a5c'), (.7, '#33457f'), (1, '#4a5a94')], orb='#f6f0d8', orbglow='#8ea6de', wall=[(0, '#151430'), (.35, '#2a2148'), (.6, '#4a2c40'), (1, '#1a1230')],
  air='#4a5ca8', air_a=.35, beam=0, lamp=1.0, hill='#0c1230', roof='#1a2450', lights='#ffd98e', curtain='#5a2c4c', tint=('#1a2050', .18, '#0a0820', .4), vig=.8, lid=.5)
DAY = replace(GOLD, L=Light(key='#fff0cc', amb='#8a7488', gain=1.06, fill=.56, bleach=.1, rim='#fffaf0', to=(-.85, .52)),
  sky=[(0, '#8fc4dc'), (.42, '#bfe0e0'), (.7, '#fbe8b8'), (1, '#ffdca0')], orbglow='#fff2c0', wall=[(0, '#c98a6a'), (.4, '#eab184'), (.65, '#e8a878'), (1, '#9a5c58')],
  air='#fff0c0', air_a=.5, beam=.7, hill='#7a9a6a', roof='#c98a72', lights='#fff6d8', curtain='#e0785a', tint=('#fff0d0', .08, '#5a2a40', .2), vig=.3)

TEAL = replace(GOLD, wall=[(0, '#123038'), (.3, '#1c5a5e'), (.55, '#3a7a70'), (.78, '#20444c'), (1, '#10262e')], air='#ffb45a', air_a=.5, curtain='#d9a03c', jumper='#c8503a', desk='#9a5c38', cover='#7a2c40', shade='#d9a03c')
GREEN = replace(GOLD, wall=[(0, '#4a2636'), (.3, '#a04a5a'), (.55, '#d0766a'), (.78, '#7a3a4c'), (1, '#341a2c')], air='#ffb07a', air_a=.55, curtain='#4a7a5a', jumper='#3f7a62', desk='#a86a4c', cover='#e0b048', shade='#e8c070', cat='#f0943a')
DOTS = dict(GOLD=['#a05636', '#d9962f', '#ee8a2e', '#2f8a72', '#38202e'], TEAL=['#1c5a5e', '#c8503a', '#ee8a2e', '#d9a03c', '#10262e'], GREEN=['#d0766a', '#3f7a62', '#f0943a', '#e0b048', '#4a2636'])

EVENING = GREEN
NIGHT = replace(GREEN, L=Light(key='#ffcf86', amb='#4a3468', gain=1.06, fill=.5, bleach=.06, rim='#ffe2a0', to=(.85, .52)), sky=JUDGE.sky, orb='#f6f0d8', orbglow='#8ea6de',
  wall=[(0, '#2a1a38'), (.35, '#5a3050'), (.6, '#8a4a58'), (1, '#2a1830')], air='#6a5aa8', air_a=.25, beam=0, lamp=.9, hill='#0c1230', roof='#1a2450', lights='#ffd98e', tint=('#2a2050', .12, '#0a0820', .3), vig=.65)
MORNING = replace(GREEN, L=DAY.L, sky=DAY.sky, orbglow=DAY.orbglow, wall=[(0, '#d88a86'), (.4, '#f0a89a'), (.65, '#eea092'), (1, '#a8606a')], air='#fff0d0', air_a=.45, beam=.7, hill='#7a9a6a', roof='#c98a72', lights='#fff6d8', tint=DAY.tint, vig=.3)
