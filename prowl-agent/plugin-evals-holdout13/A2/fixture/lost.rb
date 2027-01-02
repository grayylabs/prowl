require "date"
require_relative "store"

KEEP_DAYS = 30

def fail_with(message)
  warn message
  exit 1
end

def show(item)
  line = "##{item["id"]} #{item["what"]} (found #{item["found_on"]}, #{item["where"]})"
  line += " - claimed by #{item["claimed_by"]}" if item["status"] == "claimed"
  line += " - donated" if item["status"] == "donated"
  puts line
end

def waiting(items)
  items.select { |i| i["status"] == "waiting" }
end

def found(what, where)
  fail_with "Say what was found and where." if what.to_s.strip.empty? || where.to_s.strip.empty?
  items = Store.load
  id = (items.map { |i| i["id"] }.max || 0) + 1
  items << { "id" => id, "what" => what.strip, "where" => where.strip,
             "found_on" => Date.today.iso8601, "status" => "waiting" }
  Store.save(items)
  puts "Logged ##{id}. Put a ticket with that number on it."
end

def list
  items = waiting(Store.load)
  puts "Nothing waiting to be collected." if items.empty?
  items.each { |i| show(i) }
end

def search(word)
  fail_with "Say what to look for." if word.to_s.strip.empty?
  hits = Store.load.select { |i| i["what"].downcase.include?(word.strip.downcase) }
  puts "Nothing like that has been handed in." if hits.empty?
  hits.each { |i| show(i) }
end

def claim(id, name)
  fail_with "Say who collected it." if name.to_s.strip.empty?
  items = Store.load
  item = waiting(items).find { |i| i["id"] == Integer(id, exception: false) }
  fail_with "No item ##{id} waiting to be collected." unless item
  item["status"] = "claimed"
  item["claimed_by"] = name.strip
  Store.save(items)
  puts "##{item["id"]} handed to #{item["claimed_by"]}."
end

def clearout
  items = Store.load
  cutoff = Date.today - KEEP_DAYS
  old = waiting(items).select { |i| Date.iso8601(i["found_on"]) < cutoff }
  puts "Nothing has been here more than #{KEEP_DAYS} days." if old.empty?
  old.each do |i|
    i["status"] = "donated"
    puts "Take ##{i["id"]} #{i["what"]} to the charity shop."
  end
  Store.save(items)
end

COMMANDS = {
  "found" => method(:found),
  "list" => method(:list),
  "search" => method(:search),
  "claim" => method(:claim),
  "clearout" => method(:clearout),
}

command = COMMANDS[ARGV[0]]
fail_with "Use one of: #{COMMANDS.keys.join(", ")}" unless command
fail_with "#{ARGV[0]} takes #{command.arity} things after it." unless ARGV.length - 1 == command.arity
command.call(*ARGV[1..])
