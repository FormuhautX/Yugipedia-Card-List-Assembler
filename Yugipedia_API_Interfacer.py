import requests
import csv
import time
import math

#Card classification is whether the card is a monster, spell, or trap; Supertypes is everything else on the monster's typeline after its type (Gemini, Fusion, Effect, ect.)
csv_fieldnames = ['Card Name','Card Classification','Attribute','Level','Pendulum Scale','Type','Supertypes','Attack','Defense','Link Arrows','Link Rating','Effect','Pendulum Effect']

#Extracts the desired information from yugipedia's data formating method
def get_data(searchkey,card_data):
	try:
		#Finding where the card classification occurs
		card_info = list(filter(lambda x: f' {searchkey}  ' in x or f' {searchkey} =' in x, card_data))[0]

		#Getting the classification from the string
		card_info = card_info.split('= ')[1]
	except:
		card_info = None

	return card_info

#Cleans the effect text, returning it to as you would see it on a card
def format_eff(effect):
	effect = effect.replace('<br />','\n')

	#Removing the square brackets and the link tags within the square brackets while preserving the card's text
	effect_split = map(lambda x: x[x.find('|')+1:],effect.split('[['))
	effect = ''.join(effect_split).replace(']]','')

	#Converting effect to something writable to a CSV
	#Encoding the name into ascii to remove unicode-only characters
	effect = effect.encode('ascii',errors = 'xmlcharrefreplace')
	#Converting the encoded ascii to a string so I can get just the text without the extra formatting
	effect = str(effect)[2:-1]
	return effect

#------------------------------------------------------------------------- Start of Code -----------------------------------------------------------------------------#
#Adding headers to the csv
with open('YGO_Cards.csv', 'w') as file:
	file.truncate(0)
	csv_writer = csv.DictWriter(file,fieldnames=csv_fieldnames,delimiter='|')
	csv_writer.writeheader()

session = requests.Session()

cards = []

batch_size = 500
startpoint = '0000'
batch = []

#Declaring a number to print out to make sure the program is still running
count = 1

while len(batch) == batch_size or len(batch) == 0:
	Action_Params = {'action': 'query','cmtitle': 'Category:OCG cards','list': 'categorymembers','cmstarthexsortkey': f'{startpoint}','cmprop': 'title|sortkey','cmlimit': f'{batch_size}','format': 'json'}

	action = session.get(url='https://yugipedia.com/api.php',params=Action_Params)

	data = action.json()

	batch = data['query']['categorymembers']
	final_card = batch[len(batch)-1]
	#Converting the sortkey into an integer, adding one, then turning it back into hexadecimal so I can use it as a new cmstarthexsortkey
	startpoint = hex(int(final_card['sortkey'],16) + 1)[2:]

	i = 0 
	for card in batch:
		cards.append(batch[i]['title'])
		i += 1

	if len(batch) == 0:
		batch.append(' ')

	print(count)
	count += 1

	time.sleep(2)

print('List of cards procured')

page_groups = []
i = 0
while i < len(cards):
	page_groups.append('|'.join(cards[i:i+50]))
	i += 50

#Declaring a number to print out to make sure the program is still running
count = 1

with open('YGO_Cards.csv', 'a') as file:
	csv_writer = csv.DictWriter(file,fieldnames=csv_fieldnames,delimiter='|')
	for group in page_groups:
		time.sleep(1.1)
		Action_Params = {'action': 'query','prop':'revisions','rvprop':'content', 'titles': group,'format': 'json'}

		action = session.get(url='https://yugipedia.com/api.php',params=Action_Params)

		data = action.json()

		keys = list(data['query']['pages'].keys())

		for key in keys:
			#accessing the name of the card and the information in the article
			name = data['query']['pages'][key]['title']

			#Encoding the name into ascii to remove unicode-only characters
			name = name.encode('ascii',errors = 'xmlcharrefreplace')
			#Converting the encoded ascii to a string so I can get just the card name without the extra formatting
			name = str(name)[2:-1]

			text = data['query']['pages'][key]['revisions'][0]['*']
			
			#spliting the text of the article so I can get properties from it
			text = text.split('\n|')

			classification = get_data('card_type',text)

			print(name)
			if classification == None or classification == 'Monster':
				classification = 'Monster'
				type = get_data('types',text).split(' / ')[0]
				supertypes = set(get_data('types',text).split(' / ')[1:])
			elif 'Token' in classification:
				classification = 'Token'
				type = None
				supertypes = None
			else:
				type = get_data('property',text)
				supertypes = None

			attribute = get_data('attribute',text)
			level = get_data('level',text)
			pend_scale = get_data('pendulum_scale',text)

			attack = get_data('atk',text)
			defense = get_data('def',text)
			pend_eff = get_data('pendulum_effect',text)
			effect = get_data('text',text)

			# try:
			if classification == 'Monster' and 'Effect' not in supertypes:
				supertypes.add('Normal')
				effect = None
			# except TypeError:
			# 	pass

			try:
				link_arrows = get_data('link_arrows',text).split(', ')
				link_rating = len(link_arrows)
			except AttributeError:
			 	link_arrows = None
			 	link_rating = None

			#Trying to clean the pendulum effect text(assuming it exists)
			try:
				pend_eff = format_eff(pend_eff)
			except:
				pass

			#Trying to clean the regular effect text(assuming it exists)
			try:
				effect = format_eff(effect)
			except:
				pass

			if classification != 'Token':
				csv_writer.writerow({'Card Name': name,'Card Classification': classification,'Attribute': attribute,'Level': level,'Pendulum Scale': pend_scale,'Type': type,'Supertypes': supertypes,'Attack': attack,'Defense': defense,'Link Arrows': link_arrows,'Link Rating': link_rating,'Effect': effect,'Pendulum Effect': pend_eff})

			print(count)
			count += 1