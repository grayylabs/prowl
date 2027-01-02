# Lost Property

Reception at Eastfield Leisure Centre logs everything left in the pool, gym and changing
rooms, so it can go back to its owner. It runs on the reception PC.

    ruby lost.rb found "Red swim bag" "Changing room 1"
    ruby lost.rb list
    ruby lost.rb search goggles
    ruby lost.rb claim 4 "Sam Okafor"
    ruby lost.rb clearout

`list` shows what is waiting to be collected. `search` finds anything ever handed in
whose description contains a word, and says whether it is still here, claimed or
donated. Things are kept for 30 days; `clearout` marks older ones as donated and says
which to take to the charity shop.
