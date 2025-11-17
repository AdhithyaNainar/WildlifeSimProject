from mesa import Agent, Model
from mesa.space import MultiGrid
from mesa.time import SimultaneousActivation
from mesa.datacollection import DataCollector
from mesa.visualization.modules import CanvasGrid, ChartModule
from mesa.visualization.ModularVisualization import ModularServer
from mesa.visualization.UserParam import UserSettableParameter
from mesa.datacollection import DataCollector
import numpy as np
from mesa.visualization.modules import TextElement
from random import shuffle

class Grass(Agent):
    def __init__(self, unique_id, model,pos,max_grass):
        super().__init__(unique_id, model)
        self.ch = "p"
        self.pos=pos
        self.amount=max_grass
        self.max_grass=max_grass
    def step(self):
        if self.amount<4 and self.model.schedule.steps%10==0:
            self.amount=self.amount+1
        print(f"Grass at {self.pos} grew to {self.amount}")


import random

class DeerCarcass(Agent):
    def __init__(self, unique_id, model,weight,ch):
        super().__init__(unique_id, model)
        self.weight=weight
        self.current_weight = weight
        self.ch=ch
        self.time = 0

    def step(self):
        
        
        if self.current_weight<=0:
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
        else:
            self.current_weight = (self.current_weight-(self.weight*0.1))
            
            self.time=self.time+1

            


class Deer(Agent):
    def __init__(self, unique_id, model,gender):
        super().__init__(unique_id, model)
        self.satisfaction = 3  # Hunger level
        self.max_satisfaction = 15
        self.negative_satisfaction_steps = 0  # Starvation counter
        self.rep_cooldown = -1  # Reproduction cooldown
        self.age = 0  # Age in days
        self.lifespan = random.randint(8 * 365, 12 * 365)  # Deer live 8-12 years
        self.sick = False  # Disease status
        self.disease_chance = 0.001  # 0.1% chance per step to get sick
        self.temp_range = (-40, 15)  # Comfortable temperature range in Celsius
        if gender=="male":
            self.weight = random.uniform(70, 90)  # Weight class in kg (example: adult deer weigh 100-300kg)
        else:
            self.weight = random.uniform(40, 60)
        self.gender=gender
        self.tempthresh = 10
        self.ch="h"
        self.pregnant=False
        self.gestcount=-1
    def step(self):
        
        
        
        self.age += 1  # Increase age every day
        
        # **Disease System**
        if not self.sick and (random.random()) < self.disease_chance:
            self.sick = True
            


        # **Movement & Eating**
        neighbors = self.model.grid.get_neighborhood(self.pos, moore=True, include_center=False)


        #Change later to make it avoid predators

        #valid_neighbors = [cell for cell in neighbors if not self.model.grid.get_cell_list_contents(cell)]
        valid_neighbors = neighbors
        if valid_neighbors:
            new_position = self.random.choice(valid_neighbors)
            self.model.grid.move_agent(self, new_position)
        for agent in neighbors:
            if isinstance(agent,Deer) and agent.sick==True and agent!=self and (random.random()-0.05) < self.disease_chance:
                self.sick = True

        # Eating logic
        cell_contents = self.model.grid.get_cell_list_contents(self.pos)
        for agent in cell_contents:
            if isinstance(agent, Grass) and agent.amount > 0:
                agent.amount -= 0.5
                if self.satisfaction<1:
                    self.satisfaction=1
                    
                self.satisfaction += 2
                if self.satisfaction>self.max_satisfaction:
                    self.satisfaction=self.max_satisfaction
                    
                break
            
            
            
            if isinstance(agent, DeerCarcass) and self.sick==False and (random.random()-0.15) < self.disease_chance:
                self.sick = True


        # **Starvation System**
        if self.satisfaction < 0:
            self.negative_satisfaction_steps += 1
        else:
            self.negative_satisfaction_steps = 0
            

        # **Temperature System**
        current_temp = self.model.temperatur
        if  current_temp<self.temp_range[0]:
            if random.random()<0.01:
                #self.tempthresh -= (current_temp-self.temp_range[1])*0.1  # Lose extra energy in extreme temperatures
                self.tempthresh=-1
        if  current_temp>self.temp_range[1]:
            if random.random()<0.01:
                #self.tempthresh -= (current_temp-self.temp_range[1])*0.1  # Lose extra energy in extreme temperatures
                self.tempthresh=-1
        print(current_temp)
        if self.tempthresh<0:
            global temp_deer
            temp_deer+=1
            self.model.add_carcass(self.pos,self.weight,self.ch)
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return

        # **Death Conditions (Starvation, Disease, Old Age)**
        if self.negative_satisfaction_steps >5:
            global starved_deer
            starved_deer+=1
            self.model.add_carcass(self.pos,self.weight,self.ch)
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return
        
        if (self.sick and random.random()<0.001):
            global sick_deer
            sick_deer+=1
            self.model.add_carcass(self.pos,self.weight,self.ch)
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return
        
        if self.age >= self.lifespan:
            global old_deer
            old_deer+=1
            self.model.add_carcass(self.pos,self.weight,self.ch)
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return


        # **Reproduction**
        neighboring_deers = [
            agent for cell in neighbors for agent in self.model.grid.get_cell_list_contents(cell)
            if isinstance(agent, Deer) and agent != self and agent.gender!=self.gender
        ]
        if neighboring_deers and self.rep_cooldown < 0:
            if self.gender=="female":
                self.gestcount=50 #200
                self.rep_cooldown = 365
            else:
                self.rep_cooldown=365

            #Deer gives birth

        if self.gestcount==0:
            for i in range(2,8):
                self.model.makenew(self.pos,self.__class__)
            self.gestcount=-1

        # **Daily Decreases**
        if self.gestcount>0:
            self.gestcount=self.gestcount-1
        self.rep_cooldown -= 1
        self.satisfaction -= 1


class Fawn(Agent):
    def __init__(self, unique_id, model,gender):
        super().__init__(unique_id, model)
        self.satisfaction = 3  # Hunger level
        self.max_satisfaction = 5
        self.negative_satisfaction_steps = 0  # Starvation counter
        self.max_satisfaction=5
        self.age = 0  # Age in days
        self.maxage = 70
        self.sick = False  # Disease status
        self.sickdays=0
        self.disease_chance = 0.001  # 0.1% chance per step to get sick
        self.temp_range = (-30, 10)  # Comfortable temperature range in Celsius
        self.weight = random.uniform(3, 5)  # Weight class in kg (example: adult deer weigh 100-300kg)
        self.gender = gender
        self.tempthresh = 10
        self.ch="h"
    def step(self):
        
        
        
        self.age += 1  # Increase age every day
        
        # **Disease System**
        if not self.sick and (random.random()) < self.disease_chance:
            self.sick = True
        if self.sick==True:
            self.sickdays+=1

        # **Movement & Eating**
        


        #Change later to make it avoid predators

        #valid_neighbors = [cell for cell in neighbors if not self.model.grid.get_cell_list_contents(cell)]
        neighbors = self.model.grid.get_neighborhood(
            self.pos, moore=True, include_center=False, radius=5
        )
        deer_positions = [
            cell for cell in neighbors 
            if any(isinstance(agent, Deer) and agent.gender=="female" for agent in self.model.grid.get_cell_list_contents(cell))
        ]

        if deer_positions:
            # Find the closest deer position
            target_position = min(deer_positions, key=lambda p: self._manhattan_distance(self.pos, p))

            # Calculate the direction to move
            next_position = self._get_next_step_towards(self.pos, target_position)
            
            self.model.grid.move_agent(self,next_position)
            

            # Check if deer is in the same cell
            cell_contents = self.model.grid.get_cell_list_contents(self.pos)
            for agent in cell_contents:
                if isinstance(agent, Deer):
                    if agent.sick==True and (random.random()-0.001) < self.disease_chance:
                        self.sick=True
                    # Consume the milk
                    if self.satisfaction<1:
                        self.satisfaction=1
                    self.satisfaction += 2
                    if self.satisfaction>self.max_satisfaction:
                        self.satisfaction=self.max_satisfaction
                    break
                if isinstance(agent, DeerCarcass) and self.sick==False and (random.random()-0.05) < self.disease_chance:
                    self.sick = True
        else:
            # Move randomly if no deer are nearby
            neighbors = self.model.grid.get_neighborhood(
                self.pos, moore=True, include_center=False,
            )
            valid_neighbors = [cell for cell in neighbors if not self.model.grid.get_cell_list_contents(cell)]
            if valid_neighbors:
                new_position = self.random.choice(valid_neighbors)
                self.model.grid.move_agent(self, new_position)

        # **Starvation System**
        if self.satisfaction < 0:
            self.negative_satisfaction_steps += 1
        else:
            self.negative_satisfaction_steps = 0
            
        
        self.weight = self.weight+((self.maxage-self.age)*0.01)
        

        # **Temperature System**
        current_temp = self.model.temperatur
        if  current_temp<self.temp_range[0]:
            if random.random()<0.01:
                #self.tempthresh -= (current_temp-self.temp_range[1])*0.1  # Lose extra energy in extreme temperatures
                self.tempthresh=-1
        if  current_temp>self.temp_range[1]:
            if random.random()<0.01:
                #self.tempthresh -= (current_temp-self.temp_range[1])*0.1  # Lose extra energy in extreme temperatures
                self.tempthresh=-1

        if self.tempthresh<0:
            global temp_fawn
            temp_fawn+=1
            self.model.add_carcass(self.pos,self.weight,self.ch)
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return

        # **Death Conditions (Starvation, Disease, Old Age)**
        if self.negative_satisfaction_steps >= 2:
            global starved_fawn
            starved_fawn+=1
            self.model.add_carcass(self.pos,self.weight,self.ch)
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return
        
        if (self.sick and random.random()<0.001):
            global sick_fawn
            sick_fawn+=1
            self.model.add_carcass(self.pos,self.weight,self.ch)
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return
        
        
        #grow up mechanism

        

        
        # **Daily Decreases**
        
        self.satisfaction -= 1

        if self.age>54: #84
            self.model.growup(self,self.pos,self.gender,self.__class__)
            

    
    def _manhattan_distance(self, pos1, pos2):
        """Calculate Manhattan distance between two points."""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

    def _get_next_step_towards(self, start, goal):
        """Get the next step toward the goal."""
        x1, y1 = start
        x2, y2 = goal
        if x1 < x2:
            next_x = x1 + 1
        elif x1 > x2:
            next_x = x1 - 1
        else:
            next_x = x1

        if y1 < y2:
            next_y = y1 + 1
        elif y1 > y2:
            next_y = y1 - 1
        else:
            next_y = y1

        return (next_x, next_y)
        

















class Bandicoot(Agent):
    def __init__(self, unique_id, model,gender):
        super().__init__(unique_id, model)
        self.satisfaction = 3  # Hunger level
        self.max_satisfaction = 7*3
        self.cooldown_steps = 0
        self.negative_satisfaction_steps = 0  # Starvation counter
        self.rep_cooldown = -1  # Reproduction cooldown
        self.age = 0  # Age in days
        self.lifespan = random.randint(240, 270)  # Bandicoots lives for a few months
        self.disease_chance = 0.01  # 0.1% chance per step to get sick
        self.temp_range = (0, 30)  # Comfortable temperature range in Celsius
        if gender=="male":
            self.weight = random.uniform(0.5, 1.5)  # Weight class in kg (example: adult deer weigh 100-300kg)
        else:
            self.weight = random.uniform(0.5, 1.5)
        self.gender=gender
        self.tempthresh = 10
        self.ch="h"
        self.pregnant=False
        self.sick=False
        self.gestcount=-1
    def step(self):
        
        
        
        self.age += 1  # Increase age every day
        
        # **Disease System**
        if not self.sick and (random.random()) < self.disease_chance:
            self.sick = True
            


        # **Movement & Eating**
        neighbors = self.model.grid.get_neighborhood(self.pos, moore=True, include_center=False)


        #Change later to make it avoid predators

        #valid_neighbors = [cell for cell in neighbors if not self.model.grid.get_cell_list_contents(cell)]
        valid_neighbors = neighbors
        if valid_neighbors:
            if self.model.schedule.steps%5==0:
                new_position = self.random.choice(valid_neighbors)
                self.model.grid.move_agent(self, new_position)
        for agent in neighbors:
            if isinstance(agent,Bandicoot) and agent.sick==True and agent!=self and (random.random()-0.05) < self.disease_chance:
                self.sick = True

        # Eating logic
        cell_contents = self.model.grid.get_cell_list_contents(self.pos)
        for agent in cell_contents:
            if isinstance(agent, Grass) and agent.amount > 0 and self.cooldown_steps<=0:
                agent.amount -= 1
                if self.satisfaction<1:
                    self.satisfaction=1
                    
                self.satisfaction += 7*3
                if self.satisfaction>self.max_satisfaction:
                    self.satisfaction=self.max_satisfaction
                    
                break
            
            
            
            if isinstance(agent, DeerCarcass) and self.sick==False and (random.random()-0.15) < self.disease_chance:
                self.sick = True


        # **Starvation System**
        if self.satisfaction < 0:
            self.negative_satisfaction_steps += 1
        else:
            self.negative_satisfaction_steps = 0
            

        # **Temperature System**
        current_temp = self.model.temperatur
        if current_temp < self.temp_range[0] or current_temp > self.temp_range[1]:
            self.tempthresh -= (current_temp-self.temp_range[1])*0.1  # Lose extra energy in extreme temperatures
            

        if self.tempthresh<0:
            global temp_bandicoot
            temp_bandicoot+=1
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return

        # **Death Conditions (Starvation, Disease, Old Age)**
        if self.negative_satisfaction_steps >5:
            global starved_bandicoot
            starved_bandicoot+=1
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return
        
        if (self.sick and random.random()<0.001):
            global sick_bandicoot
            sick_bandicoot+=1
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return
        
        if self.age >= self.lifespan:
            global old_bandicoot
            old_bandicoot+=1
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return

        if self.satisfaction==7*3:
            
            self.cooldown_steps=7*3
        
        if self.cooldown_steps>0:
            self.cooldown_steps-=1
            #print(f"Tiger{self.unique_id} is resting and remaining cooldown steps is {self.cooldown_steps}")
        # **Reproduction**
        neighboring_bandicoot = [
            agent for cell in neighbors for agent in self.model.grid.get_cell_list_contents(cell)
            if isinstance(agent, Bandicoot) and agent != self and agent.gender!=self.gender
        ]
        if neighboring_bandicoot and self.rep_cooldown < 0 and self.gestcount<0:
            if self.gender=="female":
                self.gestcount=60
                self.rep_cooldown = 60
            else:
                self.rep_cooldown=60

            #Deer gives birth

        if self.gestcount==0:
            for i in range(random.randint(8,15)):
                self.model.makenew(self.pos,self.__class__)
            self.gestcount=-1

        # **Daily Decreases**
        if self.gestcount>0:
            self.gestcount=self.gestcount-1
        self.rep_cooldown -= 1
        self.satisfaction -= 1



class LilBandicoot(Agent):
    def __init__(self, unique_id, model,gender):
        super().__init__(unique_id, model)
        self.satisfaction = 3  # Hunger level
        self.max_satisfaction = 5
        self.negative_satisfaction_steps = 0  # Starvation counter
        self.max_satisfaction=5
        self.age = 0  # Age in days
        self.maxage = 40
        self.sick = False  # Disease status
        self.sickdays=0
        self.disease_chance = 0.4  # 0.1% chance per step to get sick
        self.temp_range = (0, 30)  # Comfortable temperature range in Celsius
        self.weight = random.uniform(0.1, 0.2)  # Weight class in kg (example: adult deer weigh 100-300kg)
        self.gender = gender
        self.tempthresh = 10
        self.ch="h"
    def step(self):
        
        
        
        self.age += 1  # Increase age every day
        
        # **Disease System**
        if not self.sick and (random.random()) < self.disease_chance:
            self.sick = True
        if self.sick==True:
            self.sickdays+=1

        # **Movement & Eating**
        


        #Change later to make it avoid predators

        #valid_neighbors = [cell for cell in neighbors if not self.model.grid.get_cell_list_contents(cell)]
        neighbors = self.model.grid.get_neighborhood(
            self.pos, moore=True, include_center=False, radius=5
        )
        deer_positions = [
            cell for cell in neighbors 
            if any(isinstance(agent, Bandicoot) and agent.gender=="female" for agent in self.model.grid.get_cell_list_contents(cell))
        ]

        if deer_positions:
            # Find the closest deer position
            target_position = min(deer_positions, key=lambda p: self._manhattan_distance(self.pos, p))

            # Calculate the direction to move
            next_position = self._get_next_step_towards(self.pos, target_position)
            
            self.model.grid.move_agent(self,next_position)
            

            # Check if deer is in the same cell
            cell_contents = self.model.grid.get_cell_list_contents(self.pos)
            for agent in cell_contents:
                if isinstance(agent, Bandicoot):
                    if agent.sick==True and (random.random()-0.001) < self.disease_chance:
                        self.sick=True
                    # Consume the milk
                    if self.satisfaction<1:
                        self.satisfaction=1
                    self.satisfaction += 2
                    if self.satisfaction>self.max_satisfaction:
                        self.satisfaction=self.max_satisfaction
                    break
                if isinstance(agent, DeerCarcass) and self.sick==False and (random.random()-0.05) < self.disease_chance:
                    self.sick = True
        else:
            # Move randomly if no deer are nearby
            neighbors = self.model.grid.get_neighborhood(
                self.pos, moore=True, include_center=False,
            )
            valid_neighbors = [cell for cell in neighbors if not self.model.grid.get_cell_list_contents(cell)]
            if valid_neighbors:
                new_position = self.random.choice(valid_neighbors)
                self.model.grid.move_agent(self, new_position)

        # **Starvation System**
        if self.satisfaction < 0:
            self.negative_satisfaction_steps += 1
        else:
            self.negative_satisfaction_steps = 0
            
        
        self.weight = self.weight+((self.maxage-self.age)*0.01)
        

        # **Temperature System**
        current_temp = self.model.temperatur
        if current_temp < self.temp_range[0] or current_temp > self.temp_range[1]:
            self.tempthresh -= (current_temp-self.temp_range[1])*0.1  # Lose extra energy in extreme temperatures

        if self.tempthresh<0:
            global temp_lilbandi
            temp_lilbandi+=1
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return

        # **Death Conditions (Starvation, Disease, Old Age)**
        if self.negative_satisfaction_steps >= 2:
            global starved_lilbandi
            starved_lilbandi+=1
            
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return
        
        if (self.sick and random.random()<0.01):
            global sick_lilbandi
            sick_lilbandi+=1
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return
        
        
        #grow up mechanism

        

        
        # **Daily Decreases**
        
        self.satisfaction -= 1

        if self.age>40:
            self.model.growup(self,self.pos,self.gender,self.__class__)
            

    
    def _manhattan_distance(self, pos1, pos2):
        """Calculate Manhattan distance between two points."""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

    def _get_next_step_towards(self, start, goal):
        """Get the next step toward the goal."""
        x1, y1 = start
        x2, y2 = goal
        if x1 < x2:
            next_x = x1 + 1
        elif x1 > x2:
            next_x = x1 - 1
        else:
            next_x = x1

        if y1 < y2:
            next_y = y1 + 1
        elif y1 > y2:
            next_y = y1 - 1
        else:
            next_y = y1

        return (next_x, next_y)






































class Tiger(Agent):
    """An agent that hunts deer in the simulation."""
    def __init__(self, unique_id, model,gender):
        super().__init__(unique_id, model)
        self.satisfaction = 30
        self.max_satisfaction = 70  # Initial satisfaction level
        self.negative_satisfaction_steps = 0
        self.rep_cooldown=-1
        self.age = 0
        self.lifespan = 1825
        self.cooldown_steps = 0
        self.disease_chance=0.0001
        self.temp_range = (-40,15)
        if gender=="male":
            self.weight = random.uniform(3,8)
        else:
            self.weight = random.uniform(3,8)
        self.gender = gender
        self.tempthresh = 10
        self.ch="c"
        self.sick=False
        self.gestcount=-1

    def step(self):
        global starved_tigers
        global sick_tigers
        global temp_tigers
        global old_tigers
        global hunted_deer
        global hunted_fawn
        global hunted_monitor
        
        self.age+=1

        # **Disease System**
        if not self.sick and (random.random()) < self.disease_chance:
            self.sick = True


        # "Smell" for deer within 10x10 neighborhood
        neighbors = self.model.grid.get_neighborhood(
            self.pos, moore=True, include_center=False, radius=10
        )
        deer_positions = [
        cell for cell in neighbors 
        if any(isinstance(agent, Deer) for agent in self.model.grid.get_cell_list_contents(cell))
        or any(isinstance(agent, Fawn) for agent in self.model.grid.get_cell_list_contents(cell))
        or any(isinstance(agent, Monitor) for agent in self.model.grid.get_cell_list_contents(cell))
        or any(  # Explicitly exclude carnivore carcasses
        isinstance(agent, DeerCarcass) and getattr(agent, 'ch', None) == 'h'
        for agent in self.model.grid.get_cell_list_contents(cell)
    )
        
        #and any(
        #hasattr(agent, 'ch') and agent.ch == "h" 
        #for agent in self.model.grid.get_cell_list_contents(cell)
        #    )   
        ]

        

        if deer_positions:
            shuffle(deer_positions)
            # Find the closest deer position
            target_position = min(deer_positions, key=lambda p: self._manhattan_distance(self.pos, p))

            # Calculate the direction to move
            #next_position = self._get_next_step_towards(self.pos, target_position)
            
            self.model.grid.move_agent(self,target_position)

            # Check if deer is in the same cell
            cell_contents = self.model.grid.get_cell_list_contents(self.pos)
            for agent in cell_contents:
                #if not isinstance(agent,Grass) and not isinstance(agent,DeerCarcass) and agent.weight<100 and agent.weight>10 and agent.age>1 and agent!=self and self.cooldown_steps<1:
                    # Consume the deer
                if self.satisfaction<0:
                    if isinstance(agent,DeerCarcass) and agent.time>2 and agent.ch=="h":
                        if agent.current_weight>40:
                            self.satisfaction=0
                            agent.current_weight=agent.current_weight-40
                            self.satisfaction=71
                        else:
                            self.satisfaction=0
                            self.satisfaction=self.satisfaction+agent.current_weight
                            #agent.current_weight=-1
                            #self.model.grid.remove_agent(agent)
                            #self.model.schedule.remove(agent)
                            self.model.safely_remove_agent(agent)
                            
                        break

                    if (agent.ch=="h" or agent.ch=="c") and not(isinstance(agent,Tiger)) and not(isinstance(agent,DeerCarcass)) and not(isinstance(agent,TigerCub)) and agent!=self and (5<agent.weight<100) and agent.age>2:
                        
                        #Update Hunted Amount
                        
                        if isinstance(agent,Deer):
                            hunted_deer+=1
                            self.model.add_carcass(agent.pos,agent.weight-(40),agent.ch)
                            self.satisfaction=71
                        if isinstance(agent,Fawn):
                            hunted_fawn+=1
                            self.satisfaction=round(agent.weight)+10
                        if isinstance(agent,Monitor):
                            hunted_monitor+=1
                            self.satisfaction=round(agent.weight)+10
                        
                        self.model.safely_remove_agent(agent)
                        
                        
                        
                        break       
                            
                        
                        #NOT HUNGRY
                else:
                    if agent.ch=="h" and not(isinstance(agent,Tiger)) and not(isinstance(agent,DeerCarcass))and agent!=self and (10<agent.weight<100) and agent.age>2 and self.cooldown_steps<1:
                        
                        #Update Hunted Amount

                        if isinstance(agent,Deer):
                            hunted_deer+=1
                        if isinstance(agent,Fawn):
                            hunted_fawn+=1
                        
                        
                        self.model.add_carcass(agent.pos,agent.weight-(20),agent.ch)
                        
                        self.model.safely_remove_agent(agent)
                        self.satisfaction+=50
                        break
                
            
            
                    #HUNGRY TIGER

                
        else:
            # Move randomly if no deer are nearby
            neighbors = self.model.grid.get_neighborhood(
                self.pos, moore=True, include_center=False,radius=10
            )
            valid_neighbors = [cell for cell in neighbors]
            if valid_neighbors:
                new_position = self.random.choice(valid_neighbors)
                self.model.grid.move_agent(self, new_position)
                #print("tiger is wandering")


        if self.satisfaction>70:
            self.cooldown_steps=7
            self.satisfaction=70
            
            #print(f"Tiger {self.unique_id} has eaten to its fill and will rest for {self.cooldown_steps} steps.")
        
        if self.cooldown_steps>0:
            self.cooldown_steps-=1
            #print(f"Tiger{self.unique_id} is resting and remaining cooldown steps is {self.cooldown_steps}")
            



        # Starvation mechanics
        if self.satisfaction < 0:
            self.negative_satisfaction_steps += 1
        else:
            self.negative_satisfaction_steps = 0  # Reset starvation counter

        if self.negative_satisfaction_steps >= 14:
            starved_tigers+=1
            self.model.add_carcass(self.pos,self.weight,self.ch)
            self.model.safely_remove_agent(self)
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            
            return
        
        #Disease Death

        if (self.sick and random.random()<0.001):

            sick_tigers+=1
            self.model.add_carcass(self.pos,self.weight,self.ch)
            self.model.safely_remove_agent(self)
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            
            return
        current_temp = self.model.temperatur
        if  current_temp<self.temp_range[0]:
            if random.random()<0.01:
                #self.tempthresh -= (current_temp-self.temp_range[1])*0.1  # Lose extra energy in extreme temperatures
                self.tempthresh=-1
        if  current_temp>self.temp_range[1]:
            if random.random()<0.01:
                #self.tempthresh -= (current_temp-self.temp_range[1])*0.1  # Lose extra energy in extreme temperatures
                self.tempthresh=-1

        if self.tempthresh<0:
            
            temp_tigers+=1
            self.model.add_carcass(self.pos,self.weight,self.ch)
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return
        
        if self.age >= self.lifespan:
            
            old_tigers+=1
            self.model.add_carcass(self.pos,self.weight,self.ch)
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return

        #REPRODUCTION

        
        neighboring_tigers = [
            agent for cell in neighbors for agent in self.model.grid.get_cell_list_contents(cell)
            if isinstance(agent, Tiger) and agent != self and agent.gender!=self.gender
        ]
        if neighboring_tigers and self.rep_cooldown < 0:
            if self.gender=="female":
                self.gestcount=55 #105
                self.rep_cooldown = 365
            else:
                self.rep_cooldown=365

            

        if self.gestcount==0:
            for i in range(random.randint(8,11)):
                self.model.makenew(self.pos,self.__class__)
            self.gestcount=-1

        # **Daily Decreases**
        if self.gestcount>0:
            self.gestcount=self.gestcount-1
        self.rep_cooldown -= 1
        
        # Decrease satisfaction
        self.satisfaction -= 10
        

    def _manhattan_distance(self, pos1, pos2):
        """Calculate Manhattan distance between two points."""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

    def _get_next_step_towards(self, start, goal):
        """Get the next step toward the goal."""
        x1, y1 = start
        x2, y2 = goal
        if x1 < x2:
            next_x = x1 + 1
        elif x1 > x2:
            next_x = x1 - 1
        else:
            next_x = x1

        if y1 < y2:
            next_y = y1 + 1
        elif y1 > y2:
            next_y = y1 - 1
        else:
            next_y = y1

        return (next_x, next_y)


class Monitor(Agent):
    """An agent that hunts rats and carcasses in the simulation."""
    def __init__(self, unique_id, model,gender):
        super().__init__(unique_id, model)
        self.satisfaction = 3
        self.max_satisfaction = 4  # Initial satisfaction level
        self.negative_satisfaction_steps = 0
        self.rep_cooldown=-1
        self.age = 0
        self.lifespan = random.uniform(3650,4500)
        self.cooldown_steps = 0
        self.disease_chance=0.001
        self.temp_range = (0,30)
        if gender=="male":
            self.weight = random.uniform(20,25)
        else:
            self.weight = random.uniform(15,25)
        self.gender = gender
        self.tempthresh = 10
        self.ch="c"
        self.sick=False
        self.gestcount=-1

    def step(self):
        global starved_monitor
        global sick_monitor
        global temp_monitor
        global old_monitor
        global hunted_bandicoot
        global hunted_lilbandi
        global hunted_fawn
        global hunted_lilbandi
        
        self.age+=1

        # **Disease System**
        if not self.sick and (random.random()) < self.disease_chance:
            self.sick = True


        # "Smell" for deer within 10x10 neighborhood
        neighbors = self.model.grid.get_neighborhood(
            self.pos, moore=True, include_center=False, radius=5
        )
        deer_positions = [
        cell for cell in neighbors 
        if any(isinstance(agent, Bandicoot) for agent in self.model.grid.get_cell_list_contents(cell))
        or any(isinstance(agent, LilBandicoot) for agent in self.model.grid.get_cell_list_contents(cell))
        or any(isinstance(agent, DeerCarcass) for agent in self.model.grid.get_cell_list_contents(cell))  
        ]

        

        if deer_positions:
            # Find the closest deer position
            shuffle(deer_positions)
            target_position = min(deer_positions, key=lambda p: self._manhattan_distance(self.pos, p))

            # Calculate the direction to move
            next_position = self._get_next_step_towards(self.pos, target_position)
            
            self.model.grid.move_agent(self,target_position)

            # Check if deer is in the same cell
            cell_contents = self.model.grid.get_cell_list_contents(self.pos)
            for agent in cell_contents:
                #if not isinstance(agent,Grass) and not isinstance(agent,DeerCarcass) and agent.weight<100 and agent.weight>10 and agent.age>1 and agent!=self and self.cooldown_steps<1:
                    
                if isinstance(agent,DeerCarcass) and agent.weight>1 and self.cooldown_steps<=0:
                    if self.satisfaction<0:
                        self.satisfaction=0
                    agent.current_weight=agent.current_weight-1
                    self.satisfaction+=4
                        
                                
                    break

                if (agent.ch=="h" or agent.ch=="c") and not(isinstance(agent,Tiger)) and not(isinstance(agent,DeerCarcass)) and not(isinstance(agent,TigerCub)) and agent!=self and (agent.weight<10) and agent.age>2 and self.cooldown_steps<=0:
                        
                    if self.satisfaction<0:
                        self.satisfaction=0    
                    #Update Hunted Amount
                            
                        
                    if isinstance(agent,Fawn):
                            hunted_fawn+=1
                            self.model.add_carcass(agent.pos,agent.weight-(1),agent.ch)
                            self.satisfaction+=4
                    if isinstance(agent,Bandicoot):
                        hunted_bandicoot+=1
                        self.satisfaction+=2
                    if isinstance(agent,LilBandicoot):
                        hunted_lilbandi+=1
                        self.satisfaction+1
                    
                            
                    self.model.safely_remove_agent(agent)
                            
                    
                            
                    break       
                            
                        
                    #NOT HUNGRY
                
                
                
            
            
                    #HUNGRY TIGER

                
        else:
            # Move randomly if no deer are nearby
            neighbors = self.model.grid.get_neighborhood(
                self.pos, moore=True, include_center=False,
            )
            valid_neighbors = [cell for cell in neighbors]
            if valid_neighbors:
                new_position = self.random.choice(valid_neighbors)
                self.model.grid.move_agent(self, new_position)
                #print("tiger is wandering")


        if self.satisfaction>4:
            self.satisfaction=4
            self.cooldown_steps=5
            #print(f"Tiger {self.unique_id} has eaten to its fill and will rest for {self.cooldown_steps} steps.")
        
        if self.cooldown_steps>0:
            self.cooldown_steps-=1
            #print(f"Tiger{self.unique_id} is resting and remaining cooldown steps is {self.cooldown_steps}")
            



        # Starvation mechanics
        if self.satisfaction < 0:
            self.negative_satisfaction_steps += 1
        else:
            self.negative_satisfaction_steps = 0  # Reset starvation counter

        if self.negative_satisfaction_steps >= 21:
            global starved_monitor
            starved_monitor+=1
            self.model.add_carcass(self.pos,self.weight,self.ch)
            self.model.safely_remove_agent(self)
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            
            return
        
        #Disease Death

        if (self.sick and random.random()<0.01):

            global sick_monitor
            sick_monitor+=1
            self.model.add_carcass(self.pos,self.weight,self.ch)
            self.model.safely_remove_agent(self)
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            
            return

        if self.tempthresh<0:
            global temp_monitor
            temp_monitor+=1
            self.model.add_carcass(self.pos,self.weight,self.ch)
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return
        
        if self.age >= self.lifespan:
            global old_monitor
            old_monitor+=1
            self.model.add_carcass(self.pos,self.weight,self.ch)
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return

        #REPRODUCTION

        
        neighboring_monitors = [
            agent for cell in neighbors for agent in self.model.grid.get_cell_list_contents(cell)
            if isinstance(agent, Monitor) and agent != self and agent.gender!=self.gender
        ]
        if neighboring_monitors and self.rep_cooldown < 0:
            if self.gender=="female":
                self.gestcount=37
                self.rep_cooldown = 180
            else:
                self.rep_cooldown=180

            

        if self.gestcount==0:
            for i in range(random.randint(2,5)):
                self.model.makenew(self.pos,self.__class__)
            self.gestcount=-1

        # **Daily Decreases**
        if self.gestcount>0:
            self.gestcount=self.gestcount-1
        self.rep_cooldown -= 1
        
        # Decrease satisfaction
        self.satisfaction -= 1
        

    def _manhattan_distance(self, pos1, pos2):
        """Calculate Manhattan distance between two points."""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

    def _get_next_step_towards(self, start, goal):
        """Get the next step toward the goal."""
        x1, y1 = start
        x2, y2 = goal
        if x1 < x2:
            next_x = x1 + 1
        elif x1 > x2:
            next_x = x1 - 1
        else:
            next_x = x1

        if y1 < y2:
            next_y = y1 + 1
        elif y1 > y2:
            next_y = y1 - 1
        else:
            next_y = y1

        return (next_x, next_y)






class TigerCub(Agent):
    def __init__(self, unique_id, model,gender):
        super().__init__(unique_id, model)
        self.satisfaction = 3  # Hunger level
        self.max_satisfaction = 5
        self.negative_satisfaction_steps = 0  # Starvation counter
        self.max_satisfaction=5
        self.age = 0  # Age in days
        self.maxage = 70
        self.sick = False  # Disease status
        self.sickdays=0
        self.disease_chance = 0.0001  # 0.1% chance per step to get sick
        self.temp_range = (0, 30)  # Comfortable temperature range in Celsius
        self.weight = random.uniform(3, 5)  # Weight class in kg (example: adult deer weigh 100-300kg)
        self.gender = gender
        self.tempthresh = 10
        self.ch="c"
        
    def step(self):
        
        
        self.age += 1  # Increase age every day
        
        # **Disease System**
        if not self.sick and (random.random()) < self.disease_chance:
            self.sick = True
        if self.sick==True:
            self.sickdays+=1

        # **Movement & Eating**
        


        #Change later to make it avoid predators

        #valid_neighbors = [cell for cell in neighbors if not self.model.grid.get_cell_list_contents(cell)]
        neighbors = self.model.grid.get_neighborhood(
            self.pos, moore=True, include_center=False, radius=10
        )
        tiger_positions = [
            cell for cell in neighbors 
            if any(isinstance(agent, Tiger) and agent.gender=="female" for agent in self.model.grid.get_cell_list_contents(cell))
        ]

        if tiger_positions:
            # Find the closest deer position
            target_position = min(tiger_positions, key=lambda p: self._manhattan_distance(self.pos, p))

            # Calculate the direction to move
            #next_position = self._get_next_step_towards(self.pos, target_position)
            
            self.model.grid.move_agent(self,target_position)
            

            # Check if deer is in the same cell
            cell_contents = self.model.grid.get_cell_list_contents(self.pos)
            for agent in cell_contents:
                if isinstance(agent, Tiger):
                    if agent.sick==True and (random.random()-0.001) < self.disease_chance:
                        self.sick=True
                    # Consume the milk
                    if self.satisfaction<1:
                        self.satisfaction=1
                    self.satisfaction += 2
                    if self.satisfaction>self.max_satisfaction:
                        self.satisfaction=self.max_satisfaction
                    break
                if isinstance(agent, DeerCarcass) and self.sick==False and (random.random()-0.05) < self.disease_chance:
                    self.sick = True
        else:
            # Move randomly if no deer are nearby
            neighbors = self.model.grid.get_neighborhood(
                self.pos, moore=True, include_center=False,
            )
            valid_neighbors = [cell for cell in neighbors if not self.model.grid.get_cell_list_contents(cell)]
            if valid_neighbors:
                new_position = self.random.choice(valid_neighbors)
                self.model.grid.move_agent(self, new_position)

        # **Starvation System**
        if self.satisfaction < 0:
            self.negative_satisfaction_steps += 1
        else:
            self.negative_satisfaction_steps = 0
            
        
        self.weight = self.weight+((self.maxage-self.age)*0.01)
        

        # **Temperature System**
        current_temp = self.model.temperatur
        if current_temp < self.temp_range[0] or current_temp > self.temp_range[1]:
            self.tempthresh -= (current_temp-self.temp_range[1])*0.1  # Lose extra energy in extreme temperatures

        if self.tempthresh<0:
            global temp_tigercub
            temp_tigercub+=1
            self.model.add_carcass(self.pos,self.weight,self.ch)
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return

        # **Death Conditions (Starvation, Disease, Old Age)**
        if self.negative_satisfaction_steps >= 2:
            global starved_tigercub
            starved_tigercub+=1
            self.model.add_carcass(self.pos,self.weight,self.ch)
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return
        
        if (self.sick and random.random()<0.0005):
            global sick_tigercub
            sick_tigercub+=1
            self.model.add_carcass(self.pos,self.weight,self.ch)
            #self.model.grid.remove_agent(self)
            #self.model.schedule.remove(self)
            self.model.safely_remove_agent(self)
              # Add carcass with weight
            return
        
        
        #grow up mechanism

        

        
        # **Daily Decreases**
        
        self.satisfaction -= 1

        if self.age>730: #730
            self.model.growup(self,self.pos,self.gender,self.__class__)
            

    
    def _manhattan_distance(self, pos1, pos2):
        """Calculate Manhattan distance between two points."""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

    def _get_next_step_towards(self, start, goal):
        """Get the next step toward the goal."""
        x1, y1 = start
        x2, y2 = goal
        if x1 < x2:
            next_x = x1 + 1
        elif x1 > x2:
            next_x = x1 - 1
        else:
            next_x = x1

        if y1 < y2:
            next_y = y1 + 1
        elif y1 > y2:
            next_y = y1 - 1
        else:
            next_y = y1

        return (next_x, next_y)










#DEATH CAUSE COUNTER












hunted_deer=0
starved_deer=0
sick_deer=0
old_deer=0
temp_deer=0
starved_fawn=0
sick_fawn=0
temp_fawn=0
hunted_fawn=0


starved_tigers=0
sick_tigers=0
old_tigers=0
temp_tigers=0
starved_tigercub=0
sick_tigercub=0
temp_tigercub=0

hunted_bandicoot=0
starved_bandicoot=0
sick_bandicoot=0
old_bandicoot=0
temp_bandicoot=0
starved_lilbandi=0
sick_lilbandi=0
temp_lilbandi=0
hunted_lilbandi=0

starved_monitor=0
sick_monitor=0
old_monitor=0
temp_monitor=0
hunted_monitor=0




agent_id=0

class GrassModel(Model):
    """A model with agents that randomly move to empty neighboring cells."""
   
    def __init__(self, width, height, num_agents):
        global agent_id
        global starved_deer
        global sick_deer
        global old_deer
        global temp_deer
        global starved_fawn
        global sick_fawn
        global temp_fawn
        global starved_tigers
        global sick_tigers
        global old_tigers
        global temp_tigers
        global hunted_deer
        global hunted_fawn
        global starved_tigercub
        global sick_tigercub
        global temp_tigercub
        global starved_monitor
        global sick_monitor
        global old_monitor
        global temp_monitor
        global hunted_monitor
        self.num_carcass = num_carcass
        self.num_tigers = num_tigers
        self.num_agents = num_agents
        self.num_bandicoot = num_bandicoot
        self.num_monitors = num_monitors
        self.grid = MultiGrid(width, height, torus=False)
        self.schedule = SimultaneousActivation(self)
        self.temperatur=-2
        self.seasons = ['s','f','w','sp']
        self.scount=0
        self.agents_pending_removal = set()
        # To avoid conflicts
        self.datacollector_num = DataCollector(
            {
                "Number of Hare Alive": GrassModel.alive_deer,
                "Number of Male Hare Alive": GrassModel.alive_male_deer,
                "Number of Female Hare Alive": GrassModel.alive_female_deer,
                "Number of Kits Alive": GrassModel.alive_fawn,
                "Number of Male Kits Alive": GrassModel.alive_male_fawn,
                "Number of Female Kits Alive": GrassModel.alive_female_fawn,
                "Number of Foxes Alive": GrassModel.alive_tigers,
                "Number of Male Foxes Alive": GrassModel.alive_male_tigers,
                "Number of Female Foxes Alive": GrassModel.alive_female_tigers,
                "Number of Fox Pups Alive": GrassModel.alive_tigercub,
                "Number of Male Fox Pups Alive": GrassModel.alive_male_tigercub,
                "Number of Female Fox Pups Alive": GrassModel.alive_female_tigercub,
                "Number of Bandicoots Alive": GrassModel.alive_bandicoot,
                "Number of Male Bandicoots Alive": GrassModel.alive_male_bandicoot,
                "Number of Female Bandicoots Alive": GrassModel.alive_female_bandicoot,
                "Number of Lil Bandicoots Alive": GrassModel.alive_lilbandicoot,
                "Number of Male Lil Bandicoots Alive": GrassModel.alive_male_lilbandicoot,
                "Number of Female Lil Bandicoots Alive": GrassModel.alive_female_lilbandicoot,
                "Number of Monitors Alive": GrassModel.alive_monitor,
                "Number of Male Monitors Alive": GrassModel.alive_male_monitor,
                "Number of Female Monitors Alive": GrassModel.alive_female_monitor,
                "Number of Hare Dead From Starvation":GrassModel.starvedeer,
                "Number of Hare Dead From Climate":GrassModel.tempdeer,
                "Number of Hare Dead From Diseases":GrassModel.sickdeer,
                "Number of Hare Dead From Old Age":GrassModel.olddeer,
                "Number of Hare Dead From Predation":GrassModel.hunteddeer,
                "Number of Kits Dead From Starvation":GrassModel.starvefawn,
                "Number of Kits Dead From Climate":GrassModel.tempfawn,
                "Number of Kits Dead From Diseases":GrassModel.sickfawn,
                "Number of Kits Dead From Predation":GrassModel.huntedfawn,
                "Number of Foxes Dead From Starvation":GrassModel.starvetiger,
                "Number of Foxes Dead From Climate":GrassModel.temptiger,
                "Number of Foxes Dead From Diseases":GrassModel.sicktiger,
                "Number of Fox Pups Dead From Old Age":GrassModel.oldtiger,
                "Number of Fox Pups Dead From Starvation":GrassModel.starvetigercub,
                "Number of Fox Pups Dead From Climate":GrassModel.temptigercub,
                "Number of Fox Pups Dead From Diseases":GrassModel.sicktigercub,
                "Number of Bandicoots Dead From Starvation":GrassModel.starvebandi,
                "Number of Bandicoots Dead From Climate":GrassModel.tempbandi,
                "Number of Bandicoots Dead From Diseases":GrassModel.sickbandi,
                "Number of Bandicoots Dead From Old Age":GrassModel.oldbandi,
                "Number of Bandicoots Dead From Predation":GrassModel.huntedbandi,
                "Number of Lil Bandicoots Dead From Starvation":GrassModel.starvelilbandi,
                "Number of Lil Bandicoots Dead From Climate":GrassModel.templilbandi,
                "Number of Lil Bandicoots Dead From Diseases":GrassModel.sicklilbandi,
                "Number of Lil Bandicoots Dead From Predation":GrassModel.huntedlilbandi,
                "Number of Monitors Dead From Starvation":GrassModel.starvemonitor,
                "Number of Monitors Dead From Climate":GrassModel.tempmonitor,
                "Number of Monitors Dead From Diseases":GrassModel.sickmonitor,
                "Number of Monitors Dead From Old Age":GrassModel.oldmonitor,
                "Number of Monitors Dead From Predation":GrassModel.huntedmonitor
                
                

                
            }
        )
        
        #Add Grass according to map

        for i in range(2000):
            max_grass=4
            if max_grass>0:
                x = self.random.randrange(self.grid.width)
                y = self.random.randrange(self.grid.height)
                grass = Grass(agent_id,self,(x,y),max_grass)
                self.schedule.add(grass)
                self.grid.place_agent(grass,(x,y))
                agent_id+=1

        #Add Deer

        for i in range(self.num_agents):

            agent = Deer(agent_id, self,gender = random.choice(["male","female"]))
            x = self.random.randrange(self.grid.width)
            y = self.random.randrange(self.grid.height)
            self.grid.place_agent(agent, (x, y))
            self.schedule.add(agent)
            agent_id+=1

        #Add Tigers

        for i in range(self.num_tigers):

            agent = Tiger(agent_id, self,gender = random.choice(["male","female"]))
            x = self.random.randrange(self.grid.width)
            y = self.random.randrange(self.grid.height)
            self.grid.place_agent(agent, (x, y))
            self.schedule.add(agent)
            agent_id+=1

        for i in range(self.num_bandicoot):
            agent = Bandicoot(agent_id, self,gender = random.choice(["male","female"]))
            x = self.random.randrange(self.grid.width)
            y = self.random.randrange(self.grid.height)
            self.grid.place_agent(agent, (x, y))
            self.schedule.add(agent)
            agent_id+=1

        for i in range(self.num_monitors):
            agent = Monitor(agent_id, self,gender = random.choice(["male","female"]))
            x = self.random.randrange(self.grid.width)
            y = self.random.randrange(self.grid.height)
            self.grid.place_agent(agent, (x, y))
            self.schedule.add(agent)
            agent_id+=1

        #CARCASS TESTING
        """for i in range(self.num_carcass):
            agent = DeerCarcass(agent_id, self,50,"c")
            x = self.random.randrange(self.grid.width)
            y = self.random.randrange(self.grid.height)
            self.grid.place_agent(agent, (x, y))
            self.schedule.add(agent)
            agent_id+=1"""
        for i in range(self.num_carcass):
            agent = TigerCub(agent_id, self,gender = random.choice(["male","female"]))
            x = self.random.randrange(self.grid.width)
            y = self.random.randrange(self.grid.height)
            self.grid.place_agent(agent, (x, y))
            self.schedule.add(agent)
            agent_id+=1
    
    def add_carcass(self,loc,weight,ch):
        global agent_id
        newagent = DeerCarcass(agent_id,self,weight,ch)
        x = loc[0]
        y = loc[1]
        self.grid.place_agent(newagent, loc)
        self.schedule.add(newagent)
        agent_id+=1

    def makenew(self,loc,name):
            global agent_id
            if str(name)=="<class '__main__.Deer'>":
                newagent = Fawn(agent_id,self,gender = random.choice(["male","female"]))
                x = loc[0]
                y = loc[1]
                self.grid.place_agent(newagent, loc)
                self.schedule.add(newagent)
                agent_id+=1
            if str(name)=="<class '__main__.Tiger'>":
                newagent = TigerCub(agent_id,self,gender = random.choice(["male","female"]))
                x = loc[0]
                y = loc[1]
                self.grid.place_agent(newagent, loc)
                self.schedule.add(newagent)
                agent_id+=1
            if str(name)=="<class '__main__.Bandicoot'>":
                newagent = LilBandicoot(agent_id,self,gender = random.choice(["male","female"]))
                x = loc[0]
                y = loc[1]
                self.grid.place_agent(newagent, loc)
                self.schedule.add(newagent)
                agent_id+=1

    """def temperature(self):
        if self.schedule.steps%2==0:
            self.scount+=1
            if self.scount>=4:
                self.scount=0
            if self.seasons[self.scount]=='s':
                self.temperatur=random.randint(3,12)
                return self.temperatur
            elif self.seasons[self.scount]=='f':
                self.temperatur=random.randint(-20,-6)
                return self.temperatur
            elif self.seasons[self.scount]=='w':
                self.temperatur=random.randint(-40,-20)
                return self.temperatur
            elif self.seasons[self.scount]=='sp':
                self.temperatur=random.randint(-20,0)
                return self.temperatur"""
    
    def growup(self,agent,loc,gender,name):
        sgender=gender
        global agent_id
        if str(name)=="<class '__main__.Fawn'>":
            newagent = Deer(agent_id,self,sgender)
            x = loc[0]
            y = loc[1]
            self.grid.place_agent(newagent, loc)
            self.schedule.add(newagent)
            self.safely_remove_agent(agent)
            agent_id+=1
        if str(name)=="<class '__main__.TigerCub'>":
            newagent = Tiger(agent_id,self,sgender)
            x = loc[0]
            y = loc[1]
            self.grid.place_agent(newagent, loc)
            self.schedule.add(newagent)
            self.safely_remove_agent(agent)
            agent_id+=1
        if str(name)=="<class '__main__.LilBandicoot'>":
            newagent = Bandicoot(agent_id,self,sgender)
            x = loc[0]
            y = loc[1]
            self.grid.place_agent(newagent, loc)
            self.schedule.add(newagent)
            self.safely_remove_agent(agent)
            agent_id+=1

    def safely_remove_agent(self, agent):
        """Use this instead of direct remove_agent calls"""
        self.agents_pending_removal.add(agent)

    def step(self):
        
        self.schedule.step()
        #self.temperature()
        
        self.datacollector_num.collect(self)
        #print("agents to be removed:", self.agents_pending_removal)
        for agent in self.agents_pending_removal:
            self.schedule.remove(agent)
            self.grid.remove_agent(agent)
        self.agents_pending_removal = set()
        if self.schedule.steps%91==0:
            self.scount+=1
        if self.scount>=4:
            self.scount=0
        if self.seasons[self.scount]=='s':
            self.temperatur=random.randint(7,16)#+4
            return self.temperatur
        if self.seasons[self.scount]=='f':
            self.temperatur=random.randint(-16,-2)
            return self.temperatur
        if self.seasons[self.scount]=='w':
            self.temperatur=random.randint(-30,-16)
            return self.temperatur
        if self.seasons[self.scount]=='sp':
            self.temperatur=random.randint(-16,4)
            return self.temperatur
    
    
    
    #DATA COLLECTOR STUFF
    def alive_deer(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,Deer))
    def alive_fawn(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,Fawn))
    def alive_tigers(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,Tiger))
    def alive_tigercub(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,TigerCub))
    def alive_bandicoot(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,Bandicoot))
    def alive_bandicoot(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,Bandicoot))
    def alive_lilbandicoot(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,LilBandicoot))
    def alive_monitor(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,Monitor))
    
    
    
    def alive_male_deer(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,Deer) and agent.gender=="male")
    
    def alive_female_deer(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,Deer) and agent.gender=="female")
    def alive_male_fawn(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,Fawn) and agent.gender=="male")
    
    def alive_female_fawn(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,Fawn) and agent.gender=="female")
    
    def alive_male_tigers(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,Tiger) and agent.gender=="male")
    
    def alive_female_tigers(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,Tiger) and agent.gender=="female")
    
    def alive_male_tigercub(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,TigerCub) and agent.gender=="male")
    
    def alive_female_tigercub(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,TigerCub) and agent.gender=="female")
    
    def alive_male_bandicoot(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,Bandicoot) and agent.gender=="male")
    
    def alive_female_bandicoot(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,Bandicoot) and agent.gender=="female")
    
    def alive_male_lilbandicoot(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,LilBandicoot) and agent.gender=="male")
    
    def alive_female_lilbandicoot(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,LilBandicoot) and agent.gender=="female")
    
    def alive_male_monitor(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,Monitor) and agent.gender=="male")
    
    def alive_female_monitor(model):
        return sum(1 for agent in model.schedule.agents if isinstance(agent,Monitor) and agent.gender=="female")
    
    def starvedeer(model):
        return(starved_deer)
    
    def hunteddeer(model):
        return(hunted_deer)
    
    def sickdeer(model):
        return(sick_deer) 
    def tempdeer(model):
        return(temp_deer)
    
    def olddeer(model):
        return(old_deer)
    
    def starvefawn(model):
        return(starved_fawn)
    
    def sickfawn(model):
        return(sick_fawn) 
    
    def tempfawn(model):
        return(temp_fawn)
    
    def huntedfawn(model):
        return(hunted_fawn)
    
    def starvetiger(model):
        return(starved_tigers)
    
    def sicktiger(model):
        return(sick_tigers) 
    def temptiger(model):
        return(temp_tigers)
    
    def oldtiger(model):
        return(old_tigers)
    
    def starvetigercub(model):
        return(starved_tigercub)
    
    def sicktigercub(model):
        return(sick_tigercub) 
    def temptigercub(model):
        return(temp_tigercub)

    def starvebandi(model):
        return(starved_bandicoot)
    
    def huntedbandi(model):
        return(hunted_bandicoot)
    
    def sickbandi(model):
        return(sick_bandicoot) 
    def tempbandi(model):
        return(temp_bandicoot)
    
    def oldbandi(model):
        return(old_bandicoot)
    
    def starvelilbandi(model):
        return(starved_lilbandi)
    
    def huntedlilbandi(model):
        return(hunted_lilbandi)
    
    def sicklilbandi(model):
        return(sick_lilbandi)
     
    def templilbandi(model):
        return(temp_lilbandi)
    
    def starvemonitor(model):
        return(starved_monitor)
    
    
    
    def sickmonitor(model):
        return(sick_monitor) 
    def tempmonitor(model):
        return(temp_monitor)
    
    def oldmonitor(model):
        return(old_monitor)
    def huntedmonitor(model):
        return(hunted_monitor)



# Visualization

def agent_portrayal(agent):
    portrayal={"Shape": "circle", "Filled":"true","r":0.5}
    #portrayalsq={"Shape": "square", "Filled":"true","r":0.5}
    if isinstance(agent, Grass):
        # Map grass levels to colors
        if agent.amount==4:
            portrayal["Color"] = "#08ff00"
            portrayal["Layer"] = 0
        elif agent.amount==3.5:
            portrayal["Color"] = "#08ff00"
            portrayal["Layer"] = 0
        elif agent.amount==3:
            portrayal["Color"] = "#00ffdc"
            portrayal["Layer"] = 0
        elif agent.amount==2.5:
            portrayal["Color"] = "#00ffdc"
            portrayal["Layer"] = 0
        elif agent.amount>2:
            portrayal["Color"] = "#d0ff00"
            portrayal["Layer"] = 0
        elif agent.amount==1.5:
            portrayal["Color"] = "#00ffdc"
            portrayal["Layer"] = 0
        elif agent.amount==1:
            portrayal["Color"] = "#ffb800"
            portrayal["Layer"] = 0
        elif agent.amount==1:
            portrayal["Color"] = "#ffb800"
            portrayal["Layer"] = 0
        else:
            portrayal["Color"] = "#2300ff"
            portrayal["Layer"] = 0
    elif isinstance(agent, Deer):
        portrayal["Color"] = "#7f4f00"
        portrayal["Layer"] = 2
        portrayal["r"] = 0.5
    elif isinstance(agent, Fawn):
        portrayal["Color"] = "#fff000"
        portrayal["Layer"] = 3
        portrayal["r"] = 0.3

    elif isinstance(agent,Tiger):
        portrayal["Color"] = "#fc0404"
        portrayal["Layer"] = 3
        portrayal["r"] = 0.7
    elif isinstance(agent,TigerCub):
        portrayal["Color"] = "#e40af5"
        portrayal["Layer"] = 4
        portrayal["r"] = 0.5
    elif isinstance(agent,DeerCarcass):
        portrayal["Color"] = "red" #"#015311"
        portrayal["Layer"] = 3
        portrayal["r"] = 0.5
    
    elif isinstance(agent,Bandicoot):
        portrayal["Color"] = "black"
        portrayal["Layer"] = 5
        portrayal["r"] = 0.3
    elif isinstance(agent,LilBandicoot):
        portrayal["Color"] = "pink"
        portrayal["Layer"] = 6
        portrayal["r"] = 0.3
    elif isinstance(agent,Monitor):
        portrayal["Color"] = "#0f5c1c"
        portrayal["Layer"] = 3
        portrayal["r"] = 0.5
    
    else:
        portrayal["Color"] = "#ff0000"
        portrayal["Layer"] = 1
        portrayal["r"] = 0.5
    return portrayal

# Parameters
width = 50
height = 50
num_agents = 500 #3125*2
num_tigers = 10#13
num_bandicoot = 0
num_monitors = 0
num_carcass=0


grid = CanvasGrid(agent_portrayal, width, height, 1000, 1000)

#CHART TO SHOW NUMBER OF DEER ALIVE

chart_deer_alive = ChartModule(
    [
        {"Label": "Number of Hare Alive",
         "Color":"black"},
        {"Label": "Number of Male Hare Alive",
         "Color":"#001ac0"}, {"Label": "Number of Female Hare Alive",
         "Color":"#9a00af"}
    ],
    canvas_height = 300,
    data_collector_name='datacollector_num'
    
    )

chart_fawn_alive = ChartModule(
    [
        {"Label": "Number of Kits Alive",
         "Color":"black"},
        {"Label": "Number of Male Kits Alive",
         "Color":"#61d2fd"}, {"Label": "Number of Female Kits Alive",
         "Color":"#f980eb"}
    ],
    canvas_height = 300,
    data_collector_name='datacollector_num'
    
    )

chart_tigers_alive = ChartModule(
    [
        {"Label": "Number of Foxes Alive",
         "Color":"black"},
        {"Label": "Number of Male Foxes Alive",
         "Color":"#001ac0"}, {"Label": "Number of Female Foxes Alive",
         "Color":"#9a00af"}
    ],
    canvas_height = 300,
    data_collector_name='datacollector_num'
    
    )

chart_tigercub_alive = ChartModule(
    [
        {"Label": "Number of Fox Pups Alive",
         "Color":"black"},
        {"Label": "Number of Male Fox Pups Alive",
         "Color":"#001ac0"}, {"Label": "Number of Female Fox Pups Alive",
         "Color":"#9a00af"}
    ],
    canvas_height = 300,
    data_collector_name='datacollector_num'
    
    )

chart_bandicoots_alive = ChartModule(
    [
        {"Label": "Number of Bandicoots Alive",
         "Color":"black"},
        {"Label": "Number of Male Bandicoots Alive",
         "Color":"#001ac0"}, {"Label": "Number of Female Bandicoots Alive",
         "Color":"#9a00af"}
    ],
    canvas_height = 300,
    data_collector_name='datacollector_num'
    
    )

chart_lilbandicoots_alive = ChartModule(
    [
        {"Label": "Number of Lil Bandicoots Alive",
         "Color":"black"},
        {"Label": "Number of Male Lil Bandicoots Alive",
         "Color":"#001ac0"}, {"Label": "Number of Female Lil Bandicoots Alive",
         "Color":"#9a00af"}
    ],
    canvas_height = 300,
    data_collector_name='datacollector_num'
    
    )

chart_monitors_alive = ChartModule(
    [
        {"Label": "Number of Monitors Alive",
         "Color":"black"},
        {"Label": "Number of Male Monitors Alive",
         "Color":"#001ac0"}, {"Label": "Number of Female Monitors Alive",
         "Color":"#9a00af"}
    ],
    canvas_height = 300,
    data_collector_name='datacollector_num'
    
    )

chart_causes_of_deer_death = ChartModule(
    [
        {"Label": "Number of Hare Dead From Starvation",
         "Color":"black"}, {"Label": "Number of Hare Dead From Diseases",
         "Color":"green"},
         {"Label": "Number of Hare Dead From Old Age",
         "Color":"#blue"},
         {"Label": "Number of Hare Dead From Climate",
         "Color":"yellow"},
         {"Label": "Number of Hare Dead From Predation",
         "Color":"red"}
    ],
    canvas_height = 300,
    data_collector_name='datacollector_num'
    
    )

chart_causes_of_fawn_death = ChartModule(
    [
        {"Label": "Number of Kits Dead From Starvation",
         "Color":"black"}, {"Label": "Number of Kits Dead From Diseases",
         "Color":"green"},
         {"Label": "Number of Kits Dead From Climate",
         "Color":"yellow"},
         {"Label": "Number of Kits Dead From Predation",
         "Color":"red"}
    ],
    canvas_height = 300,
    data_collector_name='datacollector_num'
    
    )






chart_causes_of_bandicoots_death = ChartModule(
    [
        {"Label": "Number of Bandicoots Dead From Starvation",
         "Color":"black"}, {"Label": "Number of Bandicoots Dead From Diseases",
         "Color":"green"},
         {"Label": "Number of Bandicoots Dead From Old Age",
         "Color":"#blue"},
         {"Label": "Number of Bandicoots Dead From Climate",
         "Color":"yellow"},
         {"Label": "Number of Bandicoots Dead From Predation",
         "Color":"red"}
    ],
    canvas_height = 300,
    data_collector_name='datacollector_num'
    
    )




chart_causes_of_lilbandi_death = ChartModule(
    [
        {"Label": "Number of Lil Bandicoots Dead From Starvation",
         "Color":"black"}, {"Label": "Number of Lil Bandicoots Dead From Diseases",
         "Color":"green"},
         {"Label": "Number of Lil Bandicoots Dead From Climate",
         "Color":"yellow"},
         {"Label": "Number of Lil Bandicoots Dead From Predation",
         "Color":"red"}
    ],
    canvas_height = 300,
    data_collector_name='datacollector_num'
    
    )

chart_causes_of_monitor_death = ChartModule(
    [
        {"Label": "Number of Monitors Dead From Starvation",
         "Color":"black"}, {"Label": "Number of Monitors Dead From Diseases",
         "Color":"green"},
         {"Label": "Number of Monitors Dead From Old Age",
         "Color":"#blue"},
         {"Label": "Number of Monitors Dead From Climate",
         "Color":"yellow"},
         {"Label": "Number of Monitors Dead From Predation",
         "Color":"red"}
    ],
    canvas_height = 300,
    data_collector_name='datacollector_num'
    
    )




chart_causes_of_tiger_death = ChartModule(
    [
        {"Label": "Number of Foxes Dead From Starvation",
         "Color":"black"}, {"Label": "Number of Foxes Dead From Diseases",
         "Color":"green"},
         {"Label": "Number of Foxes Dead From Climate",
         "Color":"yellow"}, {"Label": "Number of Foxes Dead From Old Age",
         "Color":"#blue"}
    ],
    canvas_height = 300,
    data_collector_name='datacollector_num'
    
    )

chart_causes_of_tigercub_death = ChartModule(
    [
        {"Label": "Number of Fox Pups Dead From Starvation",
         "Color":"black"}, {"Label": "Number of Fox Pups Dead From Diseases",
         "Color":"green"},
         {"Label": "Number of Fox Cubs Dead From Climate",
         "Color":"yellow"}
    ],
    canvas_height = 300,
    data_collector_name='datacollector_num'
    
    )


class BackgroundStyle(TextElement):
    def __init__(self):
        super().__init__()
        # Read the base64 string from the text file
        with open(r'C:\Users\HP\pythonstuff\Ecology\background_imagetd.txt', "r") as file:
            self.base64_image = file.read().strip()
    def render(self, model):
        return (
            f"<style>"
            f"body {{"
            f"background-image: url('{self.base64_image}'); "
            f"background-size: cover; "  # Ensure the image covers the entire window
            f"background-position: center; "  # Center the image
            "}"
            f"@media print {{"
            f"body {{"
            f"-webkit-print-color-adjust: exact !important; "
            f"print-color-adjust: exact !important; "
            f"background-image: url('{self.base64_image}') !important; "
            f"}}"
            f"}}"
            #"</style>"
            "</style>"
        )

class InfoBox(TextElement):
    def render(self, model):
        total_deer_dead = starved_deer+sick_deer+old_deer+temp_deer+hunted_deer
        total_tiger_dead = starved_tigers+sick_tigers+old_tigers+temp_tigers
        current_temp = model.temperatur
        total_deer_alive = (
            model.alive_male_deer() + model.alive_female_deer()
        )
        total_tigers_alive = (
            model.alive_male_tigers() + model.alive_female_tigers()
        )

        return (
            f"<div style='position: absolute; top: 100px; right: 20px; padding: 30px; background-color: #f0f0f0; border-radius: 5px;'>"
            f"<h3>Simulation Info</h3>"
            f"<p><b>Temperature:</b> {current_temp}°C</p>"
            f"<p><b>Total Hare Alive:</b> {total_deer_alive}</p>"
            f"<p><b>Total Foxes Alive:</b> {total_tigers_alive}</p>"
            f"<p><b>Total Hare Dead:</b> {total_deer_dead}</p>"
            
            f"</div>"
        )



info_box = InfoBox()
background_style = BackgroundStyle()

server = ModularServer(
    GrassModel, [grid,background_style,chart_deer_alive, chart_fawn_alive,
                 chart_causes_of_deer_death,chart_causes_of_fawn_death,
                 chart_tigers_alive, chart_tigercub_alive,
                 chart_causes_of_tiger_death, chart_causes_of_tigercub_death,chart_bandicoots_alive,chart_lilbandicoots_alive,
                 chart_causes_of_bandicoots_death,chart_causes_of_lilbandi_death,chart_monitors_alive,chart_causes_of_monitor_death,
                 info_box
                 ], "Grass Movement Model", {"width": width, "height": height, "num_agents": num_agents}
)
server.port = 8521
server.launch()