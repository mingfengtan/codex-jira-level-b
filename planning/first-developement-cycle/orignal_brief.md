I want to get your help to draft the project brief mark down file so the scheduler can kick off creating the tickets and assign to codex to start the execution.



Here's the description of the project, please help to refine and let me know what to put into the project brief md and so that the scheduler can start from there. Also if there;s anything need to be changed to the scheduler accordingly, please let me  update the initial MVP to reflect the change. Thanks!
```
## Overall goal: 
 - Develope a simple but fun mobile game for player to easily get started and keep interest on it. 
 - It should across platform, including at least ios, android, macos etc
 - It does not depends on backend services, excpet some of the stats service like crashline, app store stats stats etc.

## Dev env and language
 - Use flutter so it is easy to across platform
 - Use bazel for the dev management tool if needed. Or if codex can handle it correctly then can skip bazel.
 - The generated game must have comprehensive unit tests, integration test, performence test, regression test etc to have best coverages

## Coding assistant and scheduler (please add/check/refine if you think need to)
 - use git for version control
 - integrate with jira and driven by the scheduler we develoed
 - Codex or other coding assistant can do local coding, test, debug, checkin. for remote merge, must file PR and need to be proved by humnan
 - All the PR need to mark jira ticket in the commit message for tracking
 - The pr need to be posted to the corresponding Jira ticket for tracking
 - Codex can create epic/story/tasks/sub-tasks, but need to be reviewed and aproved by human by marking the ticket to "codex-ready"
 - Once ready, codex can choose to implement the tickets according to the priority(if there is) and dependencies

# Game content:
 - UI
   - main page:
     - A Graph of paths to different leveled games 
     - Already played game is in green (with stars according to score)
     - player can set optons on this page, such as music on/off, theme (limited for free user, more for paid user)
   - game page:
     - A ball flying from bottom to top.
     - A target is at the top in early games, if the ball touches the target, then player win
     - if the ball does not reach the target, then fail
     - in advanced stage, the target can be at anywhere, and might have multiple target
     - there could be obstacles:
        - Block: block the ball, and bounce back
        - Fixed angle block: reflect the ball according to the in-gress angle and the block's angle
        - blackhole: once ball hit it, the ball is dead. if close, then the path will be curved due to gravaty
        - gravity source: a ball shape which like a star of planet, and has gravity can change the path of the ball
        - anti-gravity source: it's push the ball away
     - there could be resources user can collects:
        - coins
        - in some rare event (holidays etc), user can get some misterious boxes which contains random item(s)
  - It would good that the items, e.g. balls, blocks,  blackhole, gravity source/anti-gravity source, coins etc are rendered in 3D.

 - Play and operations:
   - User can only set initial position (at the bottom line only) of ball and direction
   - If user has items, then can set items if current game allows
   - User click launch
   - The ball hits items, if hit all target(s) then win, otherwise fails
   - card:
     - Some games may forbid using some items. If user have counter card(s) then can waive the prohibition. 
     - In each game, a user can only use limited number of card, 
     - the number of card a player can use need to be unlocked one by one
     - the unlocking of one card slot need to first reach certain level(s)
     - A player needs to spend coins to unlock the card slot
     - A player can use at most 2 cards in one game if the player have unlocked sufficient card slot
     - Some very rare item can allow to use 1 or 2 cards, and only sustain for some period of time
   - when ball launch, hit items, win, fail, etc, there should be sound and haptic feedback， which can be enabled/disabled in option menus

 - Gane store
   - Before each games, player can use coins to buy items, if player has sufficient coins
   - Coins can be obtained in the game
   - User can also buy coins by using real monney

 - Items can be bought by using coins obtained in the games
    - Obstacles:
      - Block: block the ball, and bounce back
      - Fixed angle block: reflect the ball according to the in-gress angle and the block's angle
      - Adjustable angle block: similar as fixed angle block, but can adjust to any angle
      - blackhole: once ball hit it, the ball is dead. if close, then the path will be curved due to gravaty
      - gravity source: a ball shape which like a star of planet, and has gravity can change the path of the ball
      - anti-gravity source: it's push the ball away
    
    - balls:
      - light ball: mass is lighter than the normal ball
      - heavy ball: mass is heavier than the normal ball
      - light jet ball: provide small acceleration for short period of time, once start can't stop until exhausted 
      - strong jet ball: provide big acceleration for longer time, once start can't stop until exhausted 
      - stoppable light jet ball: similar as light jet engine, except play can switch on/off it until exhausted
      - stoppable strong jet ball: similar as strong jet engine, except play can switch on/off it until exhausted

    - card:
      - Some games may forbid using some items. If user have counter card(s) then can waive the prohibition. 
      - In online game, player can buy forbid card to forbid using some type of card. However this card should be applied to all the users include the player using the card
      - If the number of users who use
    - life
    - other items

 - Scoring
   - Each coin obtained add 10 score
   - According to the speed of winning a game, can get different scores, according to the level and stars

 _ Leveling
   - Player levels up when score reaches some point
   - Score minus lelveling score
   - There's penalty when the game fails.
   - When player's level reaches some level(s), can unlock card slot when player has sufficient coins.

# Online game and contest
 - It can be m v n
 - Later the game can support online game
 - Both side users can start from low level and gain scores to buy different tools
 - Different tools can be used to impact other user's ball's path



# level design tool
 - Develope a GUI tool can design/test and verify games and propose level/catagories. 
 - The tool can be used manually 
 - It's better that the tool can be used by just select options and levels to automatically generate NEW games and verify if the game is solvable
 - Integrate with release tool, or the game app can download new game without upgrade the game app, depends on the subscription

#  Monetize 
 - Support Subscription
 - Support Ads
 - Subscruotion player will have monthly coins and random item gifts.
 - player buy bigger coin package can get more extra coins and high level of gift box (wood, stone, bronze, silver, gold, diamond)

# App store release process
 I have never do that before. Will address this later, but for now please leave doc/interface/files for this purpose to release on different platforms

 


```