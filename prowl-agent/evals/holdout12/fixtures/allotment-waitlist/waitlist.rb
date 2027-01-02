require "date"
require "json"

STORE = File.join(__dir__, "waitlist.json")

def load
  File.exist?(STORE) ? JSON.parse(File.read(STORE)) : []
end

def save(people)
  File.write(STORE, JSON.pretty_generate(people) + "\n")
end

def in_order(people)
  people.sort_by { |p| [p["joined"], p["id"]] }
end

def add(name, email)
  people = load
  id = (people.map { |p| p["id"] }.max || 0) + 1
  people << { "id" => id, "name" => name, "email" => email, "joined" => Date.today.iso8601 }
  save(people)
  puts "Added #{name} as ##{id}."
end

def list
  in_order(load).each_with_index do |p, i|
    puts "#{i + 1}. ##{p['id']} #{p['name']} <#{p['email']}>, joined #{p['joined']}"
  end
end

def next_in_line
  first = in_order(load).first
  puts first ? "Offer it to #{first['name']} <#{first['email']}>." : "Nobody is waiting."
end

def remove(id)
  people = load
  person = people.find { |p| p["id"] == Integer(id) }
  abort "No such person." unless person
  people.delete(person)
  save(people)
  puts "Removed #{person['name']}."
end

COMMANDS = { "add" => :add, "list" => :list, "next" => :next_in_line, "remove" => :remove }.freeze

command = COMMANDS[ARGV[0]]
abort "Use one of: #{COMMANDS.keys.join(', ')}" unless command
send(command, *ARGV[1..])
